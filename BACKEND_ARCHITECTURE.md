# IIT Patna CET AI — Backend Architecture Specification

> **Institution**: Indian Institute of Technology Patna — Centre for Educational Technology (CET)  
> **Tech Stack**: Python 3.11+, FastAPI (ASGI), SQLite (WAL Mode), FAISS Vector Store, Google Gemini 2.5/3.5  
> **Pattern**: Decoupled Companion Architecture with Multi-Tier Fallback & Layered RAG

---

## 1. High-Level System Architecture

The CET AI backend is designed as an autonomous, high-speed asynchronous REST engine. It bridges student learning with verified institutional knowledge.

```mermaid
graph TD
    Client["React Frontend (Vite)"] -->|"REST APIs / SSE Stream"| Gateway["FastAPI API Gateway (Port 8000)"]
    
    subgraph MiddlewareLayer ["Security & Traffic Middlewares"]
        Gateway --> CORS["CORS Handler"]
        CORS --> RateLimit["Sliding-Window Rate Limiter"]
    end

    subgraph RouterLayer ["API Routers (/api)"]
        RateLimit --> R_Chat["/api/chat<br/>(Institutional RAG)"]
        RateLimit --> R_Notebooks["/api/notebooks<br/>(PDF Ingestion & Study Tools)"]
        RateLimit --> R_Books["/api/books<br/>(AI Textbook Recommender)"]
        RateLimit --> R_Health["/api/health & /api/knowledge<br/>(Diagnostics & Catalog)"]
    end

    subgraph ServiceLayer ["Core Business Services"]
        R_Chat --> LLM_Svc["Multi-Provider LLM Service"]
        R_Chat --> Retr_Svc["Knowledge Base Retriever"]
        
        R_Notebooks --> Doc_Proc["PyMuPDF Document Processor"]
        R_Notebooks --> VStore["Isolated FAISS Vector Store"]
        R_Notebooks --> Study_Svc["Active Recall Study Tools Service"]
        R_Notebooks --> Anki_Svc["Anki .apkg Export Service"]
        
        R_Books --> Book_Svc["Course Recommender Engine (Fuzzy + Schema)"]
    end

    subgraph PersistenceLayer ["Data & Storage Layer"]
        LLM_Svc --> SQLite[("SQLite Database<br/>cet_ai.db (WAL Mode)")]
        Doc_Proc --> LocalDisk["Local Disk Uploads (/uploads)"]
        Study_Svc --> SQLite
        Book_Svc --> SQLite
        Retr_Svc --> KB_JSON["Knowledge Base Mirror (/data)"]
        VStore --> FAISS_Idx["In-Memory FAISS Indices"]
    end
```

---

## 2. Request Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student Browser
    participant Gateway as FastAPI Router
    participant Cache as LRU Response Cache
    participant Service as Business Service
    participant LLM as Google Gemini (Primary)
    participant Fallback as Groq / Grounded (Fallback)
    participant DB as SQLite (WAL Mode)

    Student->>Gateway: POST /api/chat or /api/notebooks/...
    Gateway->>Gateway: Validate Request Body (Pydantic Schema)
    alt Invalid Payload
        Gateway-->>Student: 400 Bad Request with field-level details
    end

    Gateway->>Cache: Check In-Memory Cache Key
    alt Cache Hit
        Cache-->>Student: Return Instant Response (< 5ms)
    end

    Gateway->>Service: Dispatch Async Task (run_in_executor)
    Service->>Service: Retrieve relevant text chunks / validate course
    
    Service->>LLM: Generate Grounded Answer (Strict Schema / JSON)
    alt Gemini Success
        LLM-->>Service: Valid Response + Citations
    else Gemini Timeout or Quota Error
        Service->>Fallback: Failover to Groq / Curated Grounding
        Fallback-->>Service: High-speed Fallback Response
    end

    Service->>DB: Log message / Persist study artifact
    Service->>Cache: Store result in Cache
    Service-->>Gateway: Formatted Response Model
    Gateway-->>Student: 200 OK (JSON or SSE Token Stream)
```

---

## 3. Directory & Module Organization

```
backend/
├── main.py                  -> FastAPI entrypoint, lifespan, CORS, and router registration
├── config.py                -> Pydantic BaseSettings, environment variables, directories
├── database.py              -> SQLite connection manager, WAL mode setup, CRUD queries
│
├── middleware/
│   └── rate_limiter.py      -> In-memory sliding window rate limiter
│
├── models/
│   └── schemas.py           -> Pydantic input/output schemas with OpenAPI documentation
│
├── routes/
│   ├── chat.py              -> Institutional Q&A, streaming endpoints (/api/chat)
│   ├── notebooks.py         -> Workspaces, document ingestion, and study tools (/api/notebooks)
│   ├── books.py             -> Course-wise AI book recommendations (/api/books)
│   └── knowledge.py         -> Verified document catalog, system health (/api/knowledge)
│
├── services/
│   ├── llm_service.py       -> Multi-provider LLM failover (Gemini -> Groq -> OpenRouter)
│   ├── book_recommender_service.py -> Course alias resolution, fuzzy match, Gemini JSON schema
│   ├── document_processor.py -> PyMuPDF PDF extraction, text cleanup, sliding window chunker
│   ├── vector_store.py      -> Notebook-isolated FAISS indices and vector search
│   ├── embedding_service.py -> 384-dimensional dense semantic embeddings
│   ├── study_tools_service.py -> Summary, Quiz, Flashcards, and Study Guide generators
│   ├── anki_service.py      -> Native Anki .apkg deck compilation with SQLite schema
│   ├── cache_service.py     -> In-memory TTL/LRU response caching
│   └── knowledge_base.py    -> Verified institutional circulars mirror
│
└── tests/
    ├── test_chatbot.py      -> Verification of institutional Q&A guardrails
    ├── test_document_qa.py  -> Verification of FAISS vector search & page citations
    ├── test_study_tools.py  -> Summaries, diagnostic quizzes, and flashcards
    ├── test_book_recommendations.py -> Aliases, fuzzy matching, and Gemini schema
    ├── test_anki_export.py  -> Anki .apkg binary deck compilation
    ├── test_caching.py      -> LRU cache hits, TTL expirations, and invalidations
    └── test_streaming.py    -> SSE streaming chunk delivery
```

---

## 4. Multi-Tier AI Provider Fallback

```mermaid
flowchart TD
    Req["Incoming Prompt / Generation Request"] --> T1{"Tier 1: Google Gemini<br/>(gemini-2.5-flash / gemini-3.5-flash-lite)"}
    T1 -- "Success (< 2s)" --> Done["Return Answer / JSON"]
    T1 -- "Rate Limit / 5xx / Timeout" --> T2{"Tier 2: Groq SDK<br/>(openai/gpt-oss-120b)"}
    T2 -- "Success (< 800ms)" --> Done
    T2 -- "Quota Exceeded" --> T3{"Tier 3: OpenRouter<br/>(openai/gpt-4o-mini)"}
    T3 -- "Success" --> Done
    T3 -- "All Cloud APIs Unavailable" --> T4["Tier 4: Deterministic Grounded Engine<br/>(Local Sentence Extraction & Pre-verified Curricula)"]
    T4 --> Done
```

---

## 5. RAG Pipeline & Per-Notebook Isolation

```mermaid
flowchart LR
    Upload["PDF File Upload"] --> FitZ["PyMuPDF<br/>fitz.open()"]
    FitZ --> Clean["Normalize Text & Symbols"]
    Clean --> ReaderTable[("document_pages Table<br/>(Split-Screen Viewer)")]
    Clean --> Chunker["Sliding Window Chunker<br/>(600 chars, 120 char overlap)"]
    Chunker --> Embed["MiniLM Vectorizer<br/>(384 dense dimensions)"]
    Embed --> Index["Isolated FAISS Index<br/>(index_map[notebook_id])"]
```

---

## 6. SQLite Database ER Diagram

```mermaid
erDiagram
    NOTEBOOKS ||--o{ DOCUMENTS : contains
    NOTEBOOKS ||--o{ STUDY_ARTIFACTS : stores
    DOCUMENTS ||--o{ DOCUMENT_PAGES : has
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : indexed_into
    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : records

    NOTEBOOKS {
        string id PK
        string title
        string description
        string program_tag
        timestamp created_at
        timestamp updated_at
    }

    DOCUMENTS {
        string id PK
        string notebook_id FK
        string title
        string filename
        string file_path
        int page_count
        int char_count
        boolean is_institutional
        boolean is_scanned
        int file_size_bytes
    }

    DOCUMENT_PAGES {
        string id PK
        string document_id FK
        int page_number
        string title
        string content
    }

    DOCUMENT_CHUNKS {
        string id PK
        string document_id FK
        string notebook_id FK
        int chunk_index
        int page_number
        string content
    }

    STUDY_ARTIFACTS {
        string id PK
        string notebook_id FK
        string document_id
        string artifact_type
        text content_json
        timestamp created_at
    }

    CHAT_SESSIONS {
        string id PK
        timestamp created_at
    }

    CHAT_MESSAGES {
        string id PK
        string session_id FK
        string sender
        text content
        text citations_json
        boolean verified
        string engine
        timestamp created_at
    }
```
