# IITP CET AI — Project Upgrade (v2.0): Three Core Engineering Enhancements

**Project Name:** IITP CET AI — Academic Learning & Study Assistant  
**Institution:** Indian Institute of Technology Patna (IIT Patna) — Centre for Educational Technology (CET)  
**Lead Architect & Full-Stack Engineer:** Arnav Anand (`2412RES34`)  
**Evaluation:** B.Tech Capstone Project / Viva Voce Examination

---

## Executive Overview

To transform **IITP CET AI** from an initial prototype into a high-performance, production-ready academic assistant, we engineered three major full-stack capabilities:

1. **Real-Time AI Response Streaming (Server-Sent Events — SSE):** Eliminates student wait times by progressively rendering generated words on the screen as the LLM synthesizes them.
2. **AI Response Caching (Bounded In-Memory TTL Cache):** Avoids redundant API calls and eliminates latency for frequently asked institutional rules (such as attendance criteria, NEP exit options, and grading formulas) with automatic knowledge-base invalidation.
3. **One-Click Anki Flashcard Export (`.apkg` Generation):** Empowers students to export AI-generated active recall flashcards directly into the globally recognized Anki spaced-repetition format with custom IIT Patna visual styling.

All three features were integrated into the existing architecture **without modifying the database schema, without breaking existing JSON endpoints, and without regressing any of the 37 original tests** (the expanded test suite now contains **53 automated passing tests**).

---

## FEATURE 1: Real-Time AI Response Streaming using Server-Sent Events (SSE)

### 1. Why We Added It
In standard HTTP request-response cycles, when a student asks a complex question, the client must wait 4 to 10 seconds in total silence while the cloud LLM generates 300+ words. This high Time-To-First-Token (TTFT) creates friction and makes the application feel sluggish.

### 2. What Problem It Solves
- **Eliminates Perceived Latency:** The student sees the first tokens within 300–600 milliseconds.
- **Prevents Abandoned Queries:** Students can read answers progressively rather than staring at a static loading spinner.
- **Immediate Reading Flow:** The eye moves naturally as text arrives, mirroring modern platforms like ChatGPT and Claude.

### 3. How It Works (End-to-End Pipeline)

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student (Browser)
    participant Client as React Client (api.js / ReadableStream)
    participant Gateway as FastAPI Router (/api/chat/stream)
    participant Engine as LLMService (Async Generator)
    participant Provider as Google Gemini / OpenRouter API

    Student->>Client: Enters question & clicks "Ask AI"
    Client->>Gateway: POST /api/chat/stream (JSON payload)
    Gateway->>Gateway: Retrieve top-4 verified CET passages
    Gateway->>Engine: stream_answer(query, context)
    Engine->>Provider: generate_content(stream=True)
    loop As tokens are synthesized
        Provider-->>Engine: Yields token chunk
        Engine-->>Gateway: Yields ("token", {"text": chunk})
        Gateway-->>Client: event: token\ndata: {"text": chunk}\n\n
        Client-->>Student: Renders progressive text + animated cursor
    end
    Engine-->>Gateway: Yields ("sources", {"citations": [...]})
    Gateway-->>Client: event: sources\ndata: {"citations": [...]}\n\n
    Engine-->>Gateway: Yields ("done", {"session_id": "...", "verified": true})
    Gateway->>Gateway: Persist full transcript to SQLite (WAL mode)
    Gateway-->>Client: event: done\ndata: {"session_id": ...}\n\n
    Client-->>Student: Displays clickable citations tray & completion state
```

1. **Client Request:** The React frontend uses standard `fetch()` with an `AbortSignal`. We avoid `EventSource` because native browser `EventSource` only supports HTTP GET and cannot send POST JSON request bodies.
2. **Asynchronous Adapter:** In `llm_service.py`, `_async_generator_from_sync` runs blocking provider streams (Gemini `stream=True` or OpenRouter SSE) in a background thread and communicates with the FastAPI event loop via `asyncio.Queue` so the server never freezes.
3. **Structured Event Protocol:**
   - `event: token` $\rightarrow$ `data: {"text": "..."}`: Carries incremental words.
   - `event: sources` $\rightarrow$ `data: {"citations": [...]}`: Delivers verified public citations.
   - `event: done` $\rightarrow$ `data: {"session_id": "...", "verified": true, "engine": "..."}`: Signals graceful completion.
   - `event: error` $\rightarrow$ `data: {"detail": "..."}`: Emitted if a network failure occurs midway.
4. **Resilient Failure Handling:** If a provider fails *before* any tokens are emitted, the cascade automatically switches to the secondary provider or deterministic grounded fallback. If an error occurs *midway* after tokens were streamed, an explicit `event: error` is dispatched so the student is never deceived by a truncated sentence.
5. **Database Consistency:** When generation finishes, the complete accumulated message is logged into SQLite `chat_messages` so chat history is identical whether streamed or fetched via JSON.

### 4. Important Files
- **Backend:**
  - `backend/services/llm_service.py` (`_stream_gemini`, `_stream_openrouter`, `stream_answer`, `stream_notebook_answer`)
  - `backend/routes/chat.py` (`POST /api/chat/stream`)
  - `backend/routes/notebooks.py` (`POST /api/notebooks/{notebook_id}/chat/stream`)
- **Frontend:**
  - `frontend/src/services/api.js` (`consumeSseStream`, `streamChatMessage`, `streamNotebookChatMessage`)
  - `frontend/src/components/assistant/InstitutionalAssistantView.jsx` (Streaming state, live cursor, Stop button)
  - `frontend/src/components/workspace/ChatPanel.jsx` (Progressive streaming bubble, real-time citation attachment)

### 5. APIs Used
- `POST /api/chat/stream`
- `POST /api/notebooks/{notebook_id}/chat/stream`
- **Response Header:** `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `X-Accel-Buffering: no`

### 6. Actual Example
**Request:**
```http
POST /api/chat/stream HTTP/1.1
Content-Type: application/json

{"query": "What is the attendance requirement at IIT Patna?"}
```
**Streamed SSE Stream:**
```sse
event: token
data: {"text": "Based on verified public records from the "}

event: token
data: {"text": "**IIT Patna Centre for Educational Technology (CET)**:\n\n"}

event: token
data: {"text": "Students are strictly required to maintain a **minimum of 75% attendance** in all scheduled lecture and tutorial classes."}

event: sources
data: {"citations": [{"doc_title": "Academic Regulations", "source_url": "https://cet.iitp.ac.in/academic-regulations", "page": 1}]}

event: done
data: {"session_id": "sess-a9b8c7d6e5", "verified": true, "engine": "gemini-3.5-flash-lite", "confidence": "high", "retrieval_count": 4}
```

### 7. How We Tested It
- Written in `backend/tests/test_streaming.py`:
  - `test_chat_stream_validation`: Proves empty/overlength payloads reject with HTTP 400.
  - `test_chat_stream_institutional_flow`: Parses raw SSE chunks, verifies sequential `token` $\rightarrow$ `sources` $\rightarrow$ `done` events, and verifies SQLite transcript persistence.
  - `test_chat_stream_cached_replay`: Verifies that cached answers stream seamlessly with the `X-Cache: HIT` header.
  - `test_notebook_chat_stream`: Verifies notebook-isolated document QA streaming with page numbers.

### 8. Known Limitations
- If a client forcefully disconnects or closes the browser window mid-stream, the remaining ungenerated tokens are canceled, but the partial prompt was already consumed by the LLM quota.

---

## FEATURE 2: AI Response Caching (Bounded In-Memory TTL Cache)

### 1. Why We Added It
In university institutional chatbots, question distribution follows a heavy power-law (Zipf's law): over 60% of students ask the same repetitive questions every semester ("What is the 75% attendance rule?", "How do I register on Moodle?", "What are the NEP exit criteria?"). Calling Google Gemini or OpenRouter every single time wastes cloud quotas, costs money, and introduces unnecessary latency.

### 2. What Problem It Solves
- **Sub-10ms Instant Responses:** Cached questions return in milliseconds because no vector embedding or remote LLM network call is executed.
- **Quota Preservation:** Protects free-tier rate limits (15 requests/min) from exhaustion during high-traffic exam registration weeks.
- **Zero Hallucination Drift:** Ensures students get exact, vetted, reproducible answers for verified institutional policies.

### 3. How It Works (Cache Lifecycle & Architecture)

```mermaid
flowchart TD
    A["Incoming Question: 'What is the attendance rule at IIT Patna???'"] --> B["Query Normalization Service"]
    B --> C["Normalized String: 'what is the attendance rule at iit patna'"]
    C --> D["Knowledge Base Fingerprint: SHA-256(cet_knowledge.json content + mtime)"]
    D --> E["Generate Cache Key: SHA-256(fingerprint + scope + normalized_query)"]
    E --> F{"Key exists in Bounded LRU Cache?"}
    
    F -- "YES (Cache Hit)" --> G{"Is Entry Expired? (Age > 10 min)"}
    G -- "NO" --> H["X-Cache: HIT"]
    H --> I["Log user & assistant turns to SQLite with FRESH session IDs"]
    I --> J["Return Verified Answer Instantly (⚡ ~2ms)"]
    
    G -- "YES" --> K["Evict Expired Entry"]
    K --> L["X-Cache: MISS"]
    
    F -- "NO (Cache Miss)" --> L
    L --> M["Perform FAISS Vector Retrieval (Top-4 Chunks)"]
    M --> N["Call LLM Service (Gemini / OpenRouter)"]
    N --> O{"Confidence != 'none'?"}
    O -- "YES" --> P["Store in LRU Cache with Timestamp"]
    O -- "NO (Failed/Empty/Unknown)" --> Q["Do NOT Cache (Negative Cache Prevention)"]
    P --> R["Log to SQLite & Return Response"]
    Q --> R
```

1. **Safe Query Normalization:**
   Before key generation, queries are converted to lowercase, stripped of trailing question marks, exclamation points, and extra spaces.
   *Example:* `"  What is the minimum attendance requirement???  "` $\rightarrow$ `"what is the minimum attendance requirement"`.
2. **Knowledge-Base Fingerprinting:**
   The cache key is bound to a SHA-256 content fingerprint of `data/cet_knowledge.json`. If an administrator edits course credits or fees in the knowledge base, the fingerprint automatically updates, **instantly invalidating all previous cache entries without requiring a server reboot**.
3. **Bounded Thread-Safe Storage:**
   Implemented via `collections.OrderedDict` wrapped in a `threading.Lock`.
   - `max_size = 200`: When the 201st unique question arrives, the least recently used (LRU) entry is popped.
   - `ttl_seconds = 600` (10 minutes): Entries older than 10 minutes expire automatically upon next access.
4. **Strict Session & Privacy Isolation:**
   Cache entries only store the generic verified content (`response_text`, `citations`, `confidence`). When a cache hit occurs, fresh UUIDs are generated and a distinct row is written to SQLite `chat_messages`. **User conversation IDs and session metadata are never shared across students.**
5. **Negative Caching Guard:**
   If a question has no supporting context (`confidence == "none"`), it is never saved to the cache. This prevents transient network errors from being permanently cached.

### 4. Important Files
- **Backend:**
  - `backend/services/cache_service.py` (`ResponseCache`, `normalize_query`, `kb_fingerprint_tracker`)
  - `backend/config.py` (`CACHE_TTL_SECONDS = 600`, `CACHE_MAX_SIZE = 200`)
  - `backend/routes/chat.py` (Cache lookup, `X-Cache` response header, `/api/chat/cache/stats`, `/api/chat/cache/clear`)
- **Frontend:**
  - `frontend/src/components/assistant/InstitutionalAssistantView.jsx` (Displays `⚡ Instant Cache Hit` green badge on cached turns)

### 5. APIs Used
- `POST /api/chat` (Returns `X-Cache: HIT` or `X-Cache: MISS` header)
- `GET /api/chat/cache/stats` (Returns `{size, max_size, ttl_seconds, hits, misses}`)
- `POST /api/chat/cache/clear` (Administrative cache flush)

### 6. Actual Example
```bash
# 1st Request (Cache Miss — calls Gemini, takes ~1200ms)
curl -i -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" \
  -d '{"query": "What is the minimum attendance requirement?"}'
# HTTP/1.1 200 OK
# X-Cache: MISS

# 2nd Request (Cache Hit — returns in ~3ms)
curl -i -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" \
  -d '{"query": "what is the minimum attendance requirement???"}'
# HTTP/1.1 200 OK
# X-Cache: HIT
```

### 7. How We Tested It
- Written in `backend/tests/test_caching.py`:
  - `test_query_normalization`: Validates regex cleaning of casing, punctuation, and whitespaces.
  - `test_cache_set_and_get`: Tests hit/miss logic.
  - `test_cache_ttl_expiration`: Mocks 0.1s TTL and verifies automatic ejection.
  - `test_cache_lru_eviction`: Adds 4 items to a size-3 cache and proves LRU ejection of the least accessed item.
  - `test_cache_knowledge_base_invalidation`: Changes the fingerprint and verifies instant invalidation.
  - `test_unverified_responses_not_cached`: Proves negative responses are discarded.
  - `test_api_chat_caching_endpoint`: Validates HTTP headers and verifies SQLite session isolation.

### 8. Known Limitations
- Caching is presently enabled for the institutional college chatbot. Private student notebook conversations are intentionally not cached because students frequently upload new PDF documents or delete pages, changing their private context continuously.

---

## FEATURE 3: One-Click Anki Flashcard Export (`.apkg` Generation)

### 1. Why We Added It
Our application already had an AI Flashcard generator, but flashcards were trapped inside the web browser. The standard for serious engineering students preparing for competitive exams (GATE, campus placements, semester vivas) is **Anki**, an open-source spaced-repetition software tool used by millions.

### 2. What Problem It Solves
- **Enables Offline Spaced Repetition:** Students can review their flashcards on mobile phones (AnkiMobile / AnkiDroid) while traveling without internet access.
- **Algorithmically Scheduled Review:** Anki automatically schedules cards using the SM-2 spaced repetition algorithm based on student difficulty ratings.
- **Zero Friction:** Students click a single button ("Export to Anki") and instantly download an official `.apkg` deck containing all generated cards.

### 3. How It Works (Package Construction Pipeline)

```mermaid
flowchart LR
    A["Active Recall Flashcards (React Deck)"] --> B["Click 'Export to Anki'"]
    B --> C["POST /api/notebooks/{id}/study/flashcards/export"]
    C --> D["AnkiService (backend/services/anki_service.py)"]
    D --> E["Load genanki Model (IIT Patna Navy #002147 & Gold #d4af37)"]
    E --> F["Iterate Flashcards: Map Front, Back, Category, Source"]
    F --> G["Sanitize Text & Format Clean HTML Spacing"]
    G --> H["genanki.Deck(deck_id, deck_name)"]
    H --> I["Compile Anki SQLite Database (collection.anki2)"]
    I --> J["Zip into .apkg Archive in Secure Temporary File"]
    J --> K["Read binary bytes & safely delete temporary file (try...finally)"]
    K --> L["HTTP 200 application/apkg with Content-Disposition attachment"]
    L --> M["Browser Triggers Automatic Download (e.g. DSA_Notes_anki.apkg)"]
```

1. **Card Modeling:**
   Each card contains four distinct fields:
   - `{{Front}}`: Concise concept anchor or question.
   - `{{Back}}`: Grounded explanation extracted from the document.
   - `{{Category}}`: Subject tag (e.g., *Algorithms*, *Operating Systems*).
   - `{{Source}}`: Specific document provenance citation (e.g., *Lecture 3, Page 14*).
2. **IIT Patna Themed CSS:**
   The package embeds custom CSS matching our web application:
   - Golden pill badge for the category (`#fef3c7`, border `#fde68a`).
   - Deep IIT Patna Navy heading (`#002147`).
   - Clean callout answer box with a 4px golden left accent border (`#d4af37`).
3. **Safe File Handling:**
   The `.apkg` file is assembled using Python's `genanki` library and `tempfile.mkstemp()`. After binary bytes are read into RAM, the temporary file is unlinked inside a `try...finally` block to prevent disk clutter.
4. **Flexible API Design:**
   - `POST` export accepts either a direct array of flashcards from the client state OR
   - `GET` export loads the latest verified flashcard artifact from SQLite `study_artifacts`.

### 4. Important Files
- **Backend:**
  - `backend/services/anki_service.py` (`create_anki_deck_package`, `cet_anki_model`, `generate_deck_id`)
  - `backend/routes/notebooks.py` (`GET` and `POST` `/{notebook_id}/study/flashcards/export`)
  - `backend/models/schemas.py` (`AnkiExportRequest`)
- **Frontend:**
  - `frontend/src/services/api.js` (`exportFlashcardsToAnki`)
  - `frontend/src/components/workspace/FlashcardView.jsx` ("Export to Anki" button, loading spinner, success state)

### 5. APIs Used
- `GET /api/notebooks/{notebook_id}/study/flashcards/export`
- `POST /api/notebooks/{notebook_id}/study/flashcards/export`
- **Response Headers:** `Content-Type: application/apkg`, `Content-Disposition: attachment; filename="..."`, `X-Card-Count: N`

### 6. Actual Example
A deck generated from a C programming PDF:
- **Card 1 Front:** What is the purpose of the `volatile` qualifier in C?
- **Card 1 Back:** Tells the compiler that a variable's value may change at any time without any action being taken by the code, preventing improper compiler optimization.
- **Card 1 Category:** `C Language Specifications`
- **Card 1 Source:** `Programming_Handbook.pdf, Page 42`

When imported into Anki:
- Recognized immediately as deck: `IITP CET AI :: Programming Handbook`.
- Fully responsive in Anki dark mode and light mode.

### 7. How We Tested It
- Written in `backend/tests/test_anki_export.py`:
  - `test_create_anki_deck_package_unit`: Verifies generated bytes form a genuine zip archive containing `collection.anki2` and `media`.
  - `test_create_anki_deck_empty_cards_fails`: Verifies empty decks raise a descriptive `ValueError`.
  - `test_export_flashcards_post_endpoint`: Tests POST endpoint with custom card payload.
  - `test_export_flashcards_get_endpoint_with_stored_artifact`: Tests GET endpoint reading from SQLite.
  - `test_export_flashcards_not_found`: Verifies HTTP 404 when no cards have been generated.

### 8. Known Limitations
- Rich media like mathematical LaTeX equations are exported as clean unicode text; full image embedding from inside the PDF is slated for Future Scope.

---

## Complete Automated Test Verification Matrix

Every feature is covered by automated unit and regression tests in `pytest`.

```bash
# Command to execute all backend tests:
python -m pytest backend/tests -v
```

### Test Results Breakdown:

| Test File | Test Suite Focus | Test Cases | Status |
|---|---|:---:|:---:|
| `test_anki_export.py` | Anki `.apkg` format, zip integrity, GET/POST exports, 404 guards | **5 tests** | ✅ PASSED |
| `test_caching.py` | Normalization, TTL expiration, LRU eviction, KB invalidation, session isolation | **7 tests** | ✅ PASSED |
| `test_chatbot.py` | Institutional RAG QA, rate limiter, failover cascade, security guardrails | **19 tests** | ✅ PASSED |
| `test_document_qa.py` | PDF parsing, FAISS vector search, multi-document QA, scanned PDF detection | **8 tests** | ✅ PASSED |
| `test_streaming.py` | SSE event streams (`token`, `sources`, `done`), replay on cache hit, notebook streaming | **4 tests** | ✅ PASSED |
| `test_study_tools.py` | Summaries, diagnostic quizzes, flashcard generator, study guides | **10 tests** | ✅ PASSED |
| **TOTAL** | **Complete Full-Stack Backend Test Suite** | **53 tests** | **✅ 100% PASSED** |

### Frontend Build & Lint Verification:
- **Oxlint:** `npm --prefix frontend run lint` $\rightarrow$ **0 errors** across 27 files.
- **Vite Production Build:** `npm --prefix frontend run build` $\rightarrow$ **0 errors**, built in **1.85s**.

---

## Viva Voce Examination Questions & Answers (Faculty Reference)

### Q1: Why did you implement caching?
> *"Sir, institutional rules like attendance requirements and eligibility criteria do not change from minute to minute, yet multiple students ask them repeatedly. Calling Google Gemini every single time wastes API credits and introduces unnecessary latency. By implementing a bounded in-memory cache with query normalization, we return verified responses in under 5 milliseconds with zero LLM cost."*

### Q2: How does the cache handle knowledge base updates?
> *"Sir, we bind every cache key to a SHA-256 fingerprint of the knowledge base file (`cet_knowledge.json`). If our department updates a policy or fee structure in that file, the content hash changes immediately. Because the old cache keys don't match the new fingerprint, the entire cache is invalidated automatically without needing to restart the server."*

### Q3: Why didn't you use Redis for caching?
> *"Sir, we followed the software engineering principle of avoiding premature complexity. Our application is hosted as a dedicated academic assistant where a thread-safe, bounded in-memory `OrderedDict` with LRU eviction and a 10-minute TTL is fast, zero-dependency, and avoids the operational overhead of running a separate Redis daemon."*

### Q4: How does Server-Sent Events (SSE) streaming work in your system?
> *"Sir, rather than waiting for the entire response to be generated, FastAPI uses `StreamingResponse` to transmit data chunks as they arrive from the LLM provider. The backend sends structured events (`token`, `sources`, `done`), and the React client consumes the stream using standard `fetch()` and `ReadableStream`. The student sees the text appear immediately word-by-word."*

### Q5: Why didn't you use browser `EventSource` for streaming?
> *"Sir, browser `EventSource` natively only supports HTTP GET requests. Our chat queries require sending JSON request bodies with session IDs, query strings, and optional document filters. Therefore, we used `fetch()` with `ReadableStream`, which supports HTTP POST with request bodies and full abort cancellation."*

### Q6: What happens if the AI model fails mid-stream?
> *"Sir, if a failure happens before any tokens are produced, our multi-provider cascade automatically falls back to OpenRouter or our deterministic grounded engine. If an error happens midway after some tokens were already streamed, our code catches the exception and emits an explicit `event: error` rather than silently cutting off the text. The frontend informs the user, preventing any misleading partial answer."*

### Q7: How does your Anki export work?
> *"Sir, our study studio already generates active recall flashcards with questions, answers, and page citations. We use the `genanki` Python library to compile these flashcards into an Anki `.apkg` archive containing a custom-styled SQLite database (`collection.anki2`). The server returns this package as a downloadable attachment, allowing students to import it directly into Anki for spaced-repetition study on their laptops or mobile phones."*
