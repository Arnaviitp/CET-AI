# IITP CET AI — Project Domain Division & Team Responsibility Matrix

**Project Name:** IITP CET AI — Academic Learning & Study Assistant  
**College:** Indian Institute of Technology Patna (IIT Patna) — Centre for Educational Technology (CET)  
**Evaluation:** B.Tech / Capstone Viva Voce — Group 2 (5 Members)  
**Project Lead & Principal Full-Stack Architect:** Arnav Anand (`2412RES34`)

---

## 1. Domain Assignment & Ownership Matrix

| Member | Architectural Role | Core Domain & Ownership | Key Technologies & Deliverables |
|---|---|---|---|
| **1. Arnav Anand** *(Lead & Creator)* | **Principal System Architect & Full-Stack Lead** | **Domain 1: Core Architecture, AI Failover, Security, DB Core & Future Scope Audio Player** | Central FastAPI gateway, multi-provider LLM failover cascade (Gemini ↔ OpenRouter), SQLite WAL concurrency, 60 req/min rate limiter, Institutional CET chatbot (`cet.iitp.ac.in`), comprehensive automated test suite, and **Future Scope AI Audio Player Engine**. |
| **2. Nashrah Aeman** | **Study Tools Developer** | **Domain 2: Gen AI Study Studio Tools & Persistence** *(Gen AI, ML, DB)* | AI practice quiz generator (MCQs with 4 options & citations), executive summary generator, revision flashcards, syllabus study guide, regex JSON parsing, and `study_artifacts` table management. |
| **3. Aryan Aman** | **Vector Search Engineer** | **Domain 3: RAG Retrieval Pipeline & FAISS Vectors** *(ML, Gen AI, RAG)* | FAISS in-memory vector indexing (`IndexFlatIP`), 384-dimensional dense semantic embeddings (`all-MiniLM-L6-v2`), per-notebook isolated index spaces, and grounded document chat with page citations (`[Page 1]`). |
| **4. Aman Anand** | **Document Processing Engineer** | **Domain 4: Document Ingestion, PDF Processing & Chunking** *(ML / Data Pipeline)* | High-speed in-memory PDF parsing using PyMuPDF (`fitz`), academic text cleaning (stitching broken hyphenated line breaks), scanned PDF detection (`char_count < 40`), 800-char chunks with 150-char overlap. |
| **5. Junaid Ahmad Bhat** | **Frontend UI Developer** | **Domain 5: Client Workspace & UI Layouts** *(All Frontend Views)* | React 19 / Vite single-page application structure, responsive dashboard, course notebook cards, "+ New Notebook" creation modal, 3-pane study workspace layouts, document viewer with page navigation, and studio hub. |

---

## 2. In-Depth Member Breakdown (Simple Language)

---

### 👤 MEMBER 1: Arnav Anand (`2412RES34`)
### 🏛️ ROLE: Project Lead & Principal Full-Stack Architect
**Assigned Domains:** System Architecture, AI Failover, Security, DB Core, Institutional Chatbot, Testing & **Future Scope Audio Player**

#### Simple Summary:
You created the entire foundation of the platform. You built the backend server, connected all the pieces together, made sure the AI never goes down by building a multi-provider fallback system, fixed the database so it never locks up, built the official college rules chatbot, and designed the **Future Scope Audio Player Architecture**.

#### Your Specific Domains:
* **Domain 1.1: Multi-Provider AI Failover System (`llm_service.py`)**
  * *What it does:* Normally, the site uses Google Gemini (`gemini-3.5-flash-lite`). But if Gemini runs out of free requests (HTTP 429 rate limit) or times out, your code automatically catches the error and switches to OpenRouter (`gpt-4o-mini`). If internet is down, it uses a built-in document extractor. The student never sees an error screen!
* **Domain 1.2: Core Database Architecture & Concurrency (`database.py`)**
  * *What it does:* You designed the tables for notebooks, documents, and chat messages. When the site had "database is locked" errors during testing, you fixed it by turning on SQLite **WAL (Write-Ahead Logging)** mode and setting a 30-second busy timeout so multiple students can read and write at the same time.
* **Domain 1.3: Central API Gateway & Server Setup (`main.py`, `config.py`)**
  * *What it does:* Built the FastAPI backend. Configured startup checks (`lifespan`), centralized error handling, and environment settings.
* **Domain 1.4: Traffic Security & Rate Limiting (`middleware/rate_limiter.py`)**
  * *What it does:* An in-memory bouncer that watches each user's IP. If someone clicks "Ask AI" more than 60 times in 1 minute, it politely pauses them to save AI quota and stop spam attacks.
* **Domain 1.5: Institutional College Rules Chatbot (`routes/chat.py`, `retriever.py`, `cet_knowledge.json`)**
  * *What it does:* Built the chatbot that answers questions about official IIT Patna rules (like the 75% attendance rule and 'XX' grade debarment) using verified college records and links to `https://cet.iitp.ac.in/`.
* **Domain 1.6: Automated Testing Suite & Health Check (`tests/test_chatbot.py`, `/api/health`)**
  * *What it does:* Built a comprehensive automated regression testing suite in `pytest`. When you run one command in the terminal, it validates the database, file upload, AI caching, streaming, and chatbot in seconds to guarantee system stability.
* **Domain 1.7: [FUTURE SCOPE] AI Audio Player & Podcast Synthesis Engine**
  * *What it is:* **The Audio Player is an upcoming feature currently under development in your domain.** You designed the blueprint to take generated lecture summaries and synthesize them into spoken audio podcasts (with Play, Pause, speed multipliers 1x/1.25x/1.5x, and word tracking) so students can listen to their study notes hands-free.

#### The Easy Part to Show Faculty:
1. Run `python -m pytest backend/tests` in the terminal $\rightarrow$ show all **green passing tests** validating the system.
2. Open `http://127.0.0.1:8000/api/health` in your browser $\rightarrow$ show the clean JSON saying `"status": "healthy"`, `"llm_status": "Online"`.
3. In chat, ask: *"What is the attendance policy at IIT Patna?"* $\rightarrow$ show the 75% rule and the official link to `cet.iitp.ac.in`.
4. **Explain Future Scope Audio Player:** *"Sir, for our future roadmap, I have architected an AI Audio Player that will synthesize lecture summaries into audio for hands-free listening while traveling or revising."*

#### What to Say in the Viva:
> *"Sir, as the Project Lead and Principal Architect, I designed and built the complete backend foundation. I engineered our multi-provider LLM failover pipeline so if Google Gemini hits rate limits, it automatically switches to OpenRouter without breaking the user experience. I resolved our database locking issues by switching SQLite to WAL mode with a 30-second busy timeout. I built our 60 req/min rate limiter, the institutional rules chatbot, and the comprehensive automated test suite. I have also architected our future scope feature—an AI Audio Player engine for hands-free audio revision."*

---

### 👤 MEMBER 2: Nashrah Aeman (`2412RES82`)
### 🧠 ROLE: Gen AI Study Tools & Persistence Developer *(Gen AI, ML, DB)*
**Assigned Domain:** Domain 2: Gen AI Study Studio Tools & Persistence

#### Simple Summary:
She built the **Study Studio features** that turn student notes into revision materials using Generative AI, and saves them into the database so they don't disappear.

#### Her Specific Domains:
* **Domain 2.1: AI Practice Quiz Generator (`study_tools_service.py`)** — Reads document text and prompts the AI to create 3 to 5 multiple-choice questions with 4 options (A, B, C, D), correct answer indices, and explanations.
* **Domain 2.2: Chapter Summary & Formula Extractor** — Prompts the AI to summarize long chapters into an Executive Overview, Key Concept Terms, and Exam Formulas.
* **Domain 2.3: Revision Flashcards & Study Guides** — Generates active recall flashcards and syllabus guides divided into exam units with weightages.
* **Domain 2.4: Safe JSON Parser (`extract_and_parse_json`)** — Uses regex to strip away extra AI markdown so the website screens never crash.
* **Domain 2.5: Study Artifacts Database Storage (`database.py`)** — Manages saving quizzes and summaries into the `study_artifacts` table.

#### The Easy Part to Show Faculty:
* Open the website, click on the **Studio tab**, and click **"Generate Quiz"** $\rightarrow$ show the 3 practice questions with instant scoring.

#### What to Say in the Viva:
> *"Sir, I built the Gen AI Study Studio tools. I wrote the prompts that instruct large language models to generate multiple-choice quizzes, chapter summaries, and flashcards directly from lecture notes. Because LLMs sometimes return conversational markdown, I wrote `extract_and_parse_json()` to safely extract clean JSON data. I also manage the `study_artifacts` table so all generated quizzes and summaries are safely stored in our SQLite database."*

---

### 👤 MEMBER 3: Aryan Aman (`2312RES171`)
### 🔍 ROLE: RAG Retrieval Pipeline & FAISS Vector Engineer *(ML, Gen AI, RAG)*
**Assigned Domain:** Domain 3: RAG Retrieval Pipeline & FAISS Vectors

#### Simple Summary:
He built the **"Chat with your Document" search system** using **RAG (Retrieval-Augmented Generation)**. When a student asks a question about their notes, his code finds the exact 4 paragraphs in the PDF and gives them to the AI to answer with page numbers.

#### His Specific Domains:
* **Domain 3.1: Semantic Vector Search with FAISS (`vector_store.py`)** — Compares the meaning of the student's question against all paragraphs in the document in less than 10 milliseconds.
* **Domain 3.2: Dense Text Embeddings (`embedding_service.py`)** — Uses `all-MiniLM-L6-v2` to convert sentences into 384-dimensional vectors with unit normalization for cosine similarity.
* **Domain 3.3: Per-Course Index Isolation** — Keeps a separate FAISS index in memory for each course notebook so notes from different subjects never mix.
* **Domain 3.4: Context Retrieval & Page Citations (`llm_service.py`)** — Retrieves top 4 matching paragraphs inside safety tags (`<<<CONTEXT>>>`) so the AI cites exact page numbers.

#### The Easy Part to Show Faculty:
* In the chat box, type: *"Explain the features of C programming language"* $\rightarrow$ show the bulleted answer and point to the citation: `[Unacademy-Programming & Data Structures.pdf, Page 1]`.

#### What to Say in the Viva:
> *"Sir, I built the vector search engine and RAG pipeline. When a student asks a question, my code converts it into a 384-dimensional vector and searches an isolated in-memory FAISS index to find the top 4 most relevant paragraphs. I enforce per-notebook isolation so courses never mix data. I feed these paragraphs into the AI with defensive prompt boundaries, ensuring answers are strictly grounded in the document with page-level citations."*

---

### 👤 MEMBER 4: Aman Anand (`2412RES163`)
### 📄 ROLE: Document Ingestion, PDF Processing & Chunking Engineer *(ML / Data Pipeline)*
**Assigned Domain:** Domain 4: Document Ingestion, PDF Processing & Chunking

#### Simple Summary:
He built the **PDF Processing Pipeline**. When a student uploads a textbook PDF, his code reads the pages in memory, cleans up messy split words, warns if it's a scanned photocopy, and chops long text into neat overlapping paragraphs (chunks).

#### His Specific Domains:
* **Domain 4.1: Fast In-Memory PDF Reading (`document_processor.py`)** — Uses PyMuPDF (`fitz`) to read PDFs directly in RAM from byte streams 10x faster without saving temporary files.
* **Domain 4.2: Academic Text Cleaning** — Fixes broken hyphenated split words (`algo-\nrithm` $\rightarrow$ `algorithm`), removes page headers, and normalizes strange whitespace.
* **Domain 4.3: Scanned Photocopy Detection** — Warns the student if an uploaded PDF has fewer than 40 characters per page (scanned image).
* **Domain 4.4: Sliding-Window Chunking** — Slices text into **800-character chunks with 150 characters of overlap** so definitions are never cut in half.
* **Domain 4.5: Document Storage in SQLite** — Saves pages into `document_pages` and chunks into `document_chunks`.

#### The Easy Part to Show Faculty:
* Open notebook `nb-aics-dsa` and show `Unacademy-Programming & Data Structures.pdf` (275 pages) rendered cleanly on screen. Explain why the 150-char overlap keeps definitions intact.

#### What to Say in the Viva:
> *"Sir, I built the PDF ingestion and data preprocessing pipeline using PyMuPDF (fitz) for fast, in-memory text extraction. My text cleaner repairs split hyphenated words and removes page headers. I implemented a sliding-window chunker with 800 characters and 150 characters of overlap so definitions and formulas are never cut in half. I also added a check to detect scanned image PDFs and stored the chunks in SQLite."*

---

### 👤 MEMBER 5: Junaid Ahmad Bhat (`2412RES63`)
### 💻 ROLE: Frontend UI Developer
**Assigned Domain:** Domain 5: Client Workspace & UI Layouts *(All Frontend Views)*

#### Simple Summary:
He built the **entire visual web interface of the website** that students see and click on using React 19: the clean dashboard with course cards, the modal popup to create new notebooks, and the 3-pane study workspace!

#### His Specific Domains:
* **Domain 5.1: React 19 Single-Page Web App (`App.jsx`, `App.css`)** — Built the website using React 19, Vite, and Tailwind CSS for instant transitions without refreshing the browser.
* **Domain 5.2: Course Dashboard & Creation Modal (`DashboardView.jsx`, `CreateNotebookModal.jsx`)** — Built the card grid displaying course notebooks styled with IIT Patna Navy (`#002147`) and Gold (`#D4AF37`) colors, plus the popup modal to create new study notebooks.
* **Domain 5.3: 3-Pane Study Workspace (`WorkspaceView.jsx`)** — Created the 3-panel study screen layout: left file list, center PDF page reader (`DocumentPanel.jsx`), and right chat/studio panel.
* **Domain 5.4: Document Reader UI & Highlights (`DocumentPanel.jsx`, `academicFormatter.js`)** — Formats raw academic text with clean typography, highlights matching search terms, and lets students jump directly to any page number.
* **Domain 5.5: Browser State Management (`storage.js`)** — Uses localStorage so that even if the student refreshes the browser, their active notebook, filters, and settings stay saved.

#### The Easy Part to Show Faculty:
1. Open `http://localhost:5173` on screen and show how clean and responsive the dashboard is.
2. Click into notebook `nb-aics-dsa` $\rightarrow$ show how the 3-pane workspace cleanly separates documents, reading, and AI tools.
3. Click "+ New Notebook" $\rightarrow$ show the modal popup and how a new course card gets created.

#### What to Say in the Viva:
> *"Sir, I built the client web application using React 19 and Vite. I designed the responsive dashboard with course notebook cards, the notebook creation modal, and the 3-pane study workspace featuring document reading, interactive RAG chat, and study studio tools. I also implemented client-side state management in `storage.js` so student selections and active notebooks persist across browser refreshes."*

---

## 3. How the 5 Domains Connect in 5 Simple Steps

```
Step 1: Junaid's Frontend UI lets the student upload a PDF file and view their courses.
Step 2: Aman's Ingestion pipeline reads the PDF in memory and cuts it into 800-char chunks.
Step 3: Aryan's Vector Engine turns chunks into 384-dim vectors in FAISS.
Step 4: Arnav's Backend routes requests, enforces 60 req/min limits, and handles AI failover.
Step 5: Nashrah's Study Tools prompt the AI to generate quizzes and save them to SQLite.
```

---

## 4. 1-Minute Live Demo Checklist for Viva Day

Follow this exact order when presenting to faculty:

1. **Arnav (Lead):** Runs `python -m pytest backend/tests` in the terminal (shows the comprehensive suite of passing tests), opens `/api/health`, and asks the college chatbot about the 75% attendance rule. Mentions the **Future Scope Audio Player Engine**.
2. **Junaid (UI):** Opens `http://localhost:5173`, shows the dashboard cards, demonstrates the "+ New Notebook" modal, and clicks into notebook `nb-aics-dsa`.
3. **Aman (PDF):** Shows `Unacademy-Programming.pdf` (275 pages) in the reader and explains how PyMuPDF parsed it in RAM and chunked it with 150-char overlap.
4. **Aryan (Search):** Types *"Explain features of C"* in chat $\rightarrow$ shows the 3 page-accurate citations (`Page 1`) and explains FAISS vector similarity.
5. **Nashrah (Tools):** Opens the Studio tab, clicks an MCQ to show instant scoring and explanation, and explains the regex JSON cleaner and SQLite storage.
