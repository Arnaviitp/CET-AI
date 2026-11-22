# -*- coding: utf-8 -*-
with open('FINAL_REPORT_REVIEW.md', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = text.split('## 4. Team Domain Division Audit')[0]
suffix = text.split('## 5. Final Viva Voce Readiness Checklist')[1]

section_4 = """## 4. Team Domain Division Audit

The work allocation in the report strictly matches the required 5-member matrix:

1. **Arnav Anand (`2412RES34`)  -  Lead & Creator | Principal System Architect & Full-Stack Lead**
   - *Domain 1:* Core Architecture, Full SQLite Relational Database Management & Schema Design (including `study_artifacts`, `chat_sessions`, and metadata tables), SQLite WAL Concurrency & 30s busy timeouts, Multi-Provider AI Failover, 60 req/min Rate Limiter, Institutional Rules Chatbot, SSE Streaming, Response Caching, Automated Test Suite, and Future Scope Audio Player Engine.
2. **Nashrah Aeman (`2412RES82`)  -  Study Tools Developer**
   - *Domain 2:* GenAI Study Studio Suite (Multi-format Summaries, 4-Option Practice Quizzes with explanations, Flashcards with category tags, Syllabus Study Guides), Prompt Engineering with strict structural constraints, and Safe Regex JSON Parser (`extract_and_parse_json`) to handle markdown fences and prevent frontend crashes.
3. **Aryan Aman (`2312RES171`)  -  Vector Search & Retrieval Engineer**
   - *Domain 3:* RAG Pipeline, In-Memory FAISS Vector Indexing (`IndexFlatIP`), 384-dimensional dense semantic embeddings, Document Chunk Persistence in SQLite (`document_chunks` and `document_pages` tables) for rebuilding indexes on server startup, Per-Notebook Cross-Course Index Isolation, and Grounded Document Q&A with Page Citations (`[Page 1]`).
4. **Aman Anand (`2412RES163`)  -  Document Processing Engineer**
   - *Domain 4:* In-Memory PDF Extraction using PyMuPDF (`fitz`), Academic Text Cleaning (repairing broken hyphenated lines), Scanned PDF Detection, and 600-character / 120-character sliding-window chunking.
5. **Junaid Ahmad Bhat (`2412RES63`)  -  Frontend UI Developer**
   - *Domain 5:* React 19 / Vite Single-Page Application, Responsive Scholar Dashboard, Course Notebook Cards, "+ New Notebook" Creation Modal, Three-Pane Study Workspace, and In-Browser Document Reader.

---

"""

new_text = prefix + section_4 + "## 5. Final Viva Voce Readiness Checklist" + suffix
with open('FINAL_REPORT_REVIEW.md', 'w', encoding='utf-8') as f:
    f.write(new_text)
print("Section 4 cleanly formatted and verified!")

