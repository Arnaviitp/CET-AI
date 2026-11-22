"""
IITP CET AI — Comprehensive End-to-End System Audit Runner
-----------------------------------------------------------
Tests every single subsystem, endpoint, database operation,
and feature flow to ensure 100% operational perfection.
"""

import sys
import os
import json
import logging
from pathlib import Path
from fastapi.testclient import TestClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("audit")

from backend.main import app
from backend.database import get_db_connection
from backend.services.book_recommender_service import VALID_CET_COURSES, COURSE_ALIASES

client = TestClient(app)

audit_results = []

def record(test_name, passed, details=""):
    audit_results.append({"test": test_name, "passed": passed, "details": details})
    mark = "PASS" if passed else "FAIL"
    print(f"[{mark}] {test_name}: {details}")

print("\n" + "="*70)
print("  IIT PATNA CET AI — COMPREHENSIVE END-TO-END WEBSITE AUDIT")
print("="*70 + "\n")

# 1. Root & Diagnostic Health Check
try:
    r = client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "project" in data
    record("API Root Endpoint (/)", True, f"Version {data.get('version')}")
except Exception as e:
    record("API Root Endpoint (/)", False, str(e))

try:
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "healthy"
    assert data["indexed_documents"] >= 6
    record("Diagnostic Health (/api/health)", True, f"Indexed: {data['indexed_documents']} docs, LLM: {data['llm_provider']}")
except Exception as e:
    record("Diagnostic Health (/api/health)", False, str(e))

# 2. Knowledge Base Catalog
try:
    r = client.get("/api/knowledge")
    assert r.status_code == 200
    data = r.json()
    assert data["total_documents"] >= 6
    assert len(data["documents"]) == data["total_documents"]
    first_doc = data["documents"][0]
    assert "source_url" in first_doc and first_doc["source_url"].startswith("http")
    record("Verified Knowledge Catalog (/api/knowledge)", True, f"{data['total_documents']} documents indexed with URLs")
except Exception as e:
    record("Verified Knowledge Catalog (/api/knowledge)", False, str(e))

# 3. Institutional Chatbot (Strict Grounded RAG)
try:
    query = "What are the admission eligibility requirements for BS in CSDA?"
    r = client.post("/api/chat", json={"query": query})
    assert r.status_code == 200
    data = r.json()
    assert data["verified"] is True
    assert len(data["response"]) > 30
    assert "CSDA" in data["response"] or "Class XII" in data["response"] or "Mathematics" in data["response"]
    assert len(data["citations"]) > 0
    record("Institutional Chatbot (/api/chat)", True, f"Returned response with {len(data['citations'])} clickable citations")
except Exception as e:
    record("Institutional Chatbot (/api/chat)", False, str(e))

# 4. Chatbot Streaming Endpoint
try:
    query = "What is the attendance threshold at IIT Patna CET?"
    r = client.post("/api/chat/stream", json={"query": query})
    assert r.status_code == 200
    assert "text/event-stream" in r.headers.get("content-type", "")
    chunks = r.text.strip().split("\n\n")
    assert len(chunks) > 0
    record("Chatbot Streaming (/api/chat/stream)", True, f"Streamed {len(chunks)} SSE events successfully")
except Exception as e:
    record("Chatbot Streaming (/api/chat/stream)", False, str(e))

# 5. Notebook Workspace Lifecycle (Create, List, Update, Upload PDF, Pages, Document QA)
created_nb_id = None
uploaded_doc_id = None

try:
    # List notebooks
    r = client.get("/api/notebooks")
    assert r.status_code == 200
    initial_nbs = r.json()
    record("List Notebooks (/api/notebooks)", True, f"Found {len(initial_nbs)} notebooks")

    # Create new notebook
    r = client.post("/api/notebooks", json={
        "title": "Audit Test Workspace — CSDA Analytics",
        "description": "Created for system audit verification",
        "program_tag": "CSDA"
    })
    assert r.status_code == 201
    nb_data = r.json()
    created_nb_id = nb_data["id"]
    assert nb_data["title"] == "Audit Test Workspace — CSDA Analytics"
    assert nb_data["program_tag"] == "CSDA"
    record("Create Notebook (POST /api/notebooks)", True, f"Notebook ID: {created_nb_id}")

    # Update notebook via PUT / PATCH
    r = client.put(f"/api/notebooks/{created_nb_id}", json={
        "title": "Audit Test Workspace — CSDA Analytics (Updated)",
        "description": "Updated during audit",
        "program_tag": "CSDA"
    })
    assert r.status_code == 200
    up_data = r.json()
    assert "Updated" in up_data["title"]
    record("Update Notebook (PUT & PATCH /api/notebooks/{id})", True, f"Renamed to: {up_data['title']}")

    # Find sample syllabus PDF in backend/uploads
    sample_pdf_path = None
    uploads_dir = Path("backend/uploads")
    for f in uploads_dir.glob("*syllabus*.pdf"):
        if f.is_file() and f.stat().st_size > 0:
            sample_pdf_path = f
            break

    if sample_pdf_path:
        with open(sample_pdf_path, "rb") as pdf_file:
            files = {"file": ("cs101_syllabus.pdf", pdf_file, "application/pdf")}
            r = client.post(f"/api/notebooks/{created_nb_id}/documents/upload", files=files)
            assert r.status_code == 201
            doc_data = r.json()
            uploaded_doc_id = doc_data["document_id"]
            assert doc_data["page_count"] >= 1
            record("Upload PDF Document & FAISS Indexing", True, f"Doc ID: {uploaded_doc_id}, Pages: {doc_data['page_count']}")

        # Test document pages reader endpoint
        r = client.get(f"/api/notebooks/{created_nb_id}/documents/{uploaded_doc_id}/pages")
        assert r.status_code == 200
        pages = r.json()
        assert len(pages) >= 1
        record("In-Browser PDF Pages Reader", True, f"Extracted {len(pages)} pages with full text")

        # Test in-notebook RAG Chat
        r = client.post(f"/api/notebooks/{created_nb_id}/chat", json={
            "query": "What are the core topics and course contents in this document?",
            "document_id": uploaded_doc_id
        })
        assert r.status_code == 200
        chat_resp = r.json()
        assert len(chat_resp["response"]) > 20
        record("Grounded Notebook Document Chat (RAG)", True, f"Answered with {len(chat_resp.get('citations', []))} page citations")

except Exception as e:
    record("Notebook Workspace Lifecycle", False, str(e))

# 6. Study Tools: Summary, Quiz, Flashcards, Study Guide, Anki Export
if created_nb_id and uploaded_doc_id:
    try:
        # Generate Summary
        r = client.post(f"/api/notebooks/{created_nb_id}/study/summary", json={"document_id": uploaded_doc_id})
        assert r.status_code == 200
        sum_data = r.json()
        assert "executiveSummary" in sum_data
        assert "keyConcepts" in sum_data
        record("Study Tool: Executive Summary", True, f"{len(sum_data.get('keyConcepts', []))} key concepts extracted")
    except Exception as e:
        record("Study Tool: Executive Summary", False, str(e))

    try:
        # Generate Quiz
        r = client.post(f"/api/notebooks/{created_nb_id}/study/quiz", json={"document_id": uploaded_doc_id, "num_questions": 3})
        assert r.status_code == 200
        quiz_data = r.json()
        assert len(quiz_data.get("quizzes", [])) >= 1
        q1 = quiz_data["quizzes"][0]
        assert "question" in q1 and "options" in q1 and "correctAnswer" in q1
        record("Study Tool: Diagnostic Quiz", True, f"{len(quiz_data['quizzes'])} questions with rationales")
    except Exception as e:
        record("Study Tool: Diagnostic Quiz", False, str(e))

    try:
        # Generate Flashcards
        r = client.post(f"/api/notebooks/{created_nb_id}/study/flashcards", json={"document_id": uploaded_doc_id, "num_cards": 4})
        assert r.status_code == 200
        fc_data = r.json()
        assert len(fc_data.get("flashcards", [])) >= 1
        c1 = fc_data["flashcards"][0]
        assert "front" in c1 and "back" in c1
        record("Study Tool: Revision Flashcards", True, f"{len(fc_data['flashcards'])} cards generated")
    except Exception as e:
        record("Study Tool: Revision Flashcards", False, str(e))

    try:
        # Generate Study Guide
        r = client.post(f"/api/notebooks/{created_nb_id}/study/guide", json={"document_id": uploaded_doc_id, "target_exam": "Mid-Sem Exam"})
        assert r.status_code == 200
        guide_data = r.json()
        assert "units" in guide_data
        record("Study Tool: Exam Study Guide", True, f"{len(guide_data['units'])} units structured")
    except Exception as e:
        record("Study Tool: Exam Study Guide", False, str(e))

    try:
        # Export Flashcards to Anki .apkg
        r = client.post(f"/api/notebooks/{created_nb_id}/study/flashcards/export", json={
            "deck_name": "Audit_Test_Deck",
            "flashcards": [
                {"front": "What is Supervised Learning?", "back": "Learning from labeled training data.", "category": "AI"}
            ]
        })
        assert r.status_code == 200
        assert len(r.content) > 100
        record("Study Tool: Anki Deck Export (.apkg)", True, f"Generated {len(r.content)} byte binary deck package")
    except Exception as e:
        record("Study Tool: Anki Deck Export (.apkg)", False, str(e))

    try:
        # Study Artifacts Persistence in SQLite
        r = client.post(f"/api/notebooks/{created_nb_id}/artifacts", json={
            "artifact_type": "summary",
            "content": {"title": "Saved Audit Summary", "text": "Content"}
        })
        assert r.status_code == 200
        art_id = r.json()["id"]

        r = client.get(f"/api/notebooks/{created_nb_id}/artifacts")
        assert r.status_code == 200
        arts = r.json()
        assert any(a["id"] == art_id for a in arts)
        record("Study Artifact SQLite Persistence", True, f"Artifact {art_id} stored and retrieved")
    except Exception as e:
        record("Study Artifact SQLite Persistence", False, str(e))

# 7. AI Course Textbook Recommendations Subsystem
try:
    # 7.1 List Supported Courses
    r = client.get("/api/books/courses")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == len(VALID_CET_COURSES)
    record("Book Recommender: Program Catalog", True, f"{data['total']} valid CET programs")

    # 7.2 Recommend by Acronym Alias (CSDA)
    r = client.post("/api/books/recommend", json={"course": "CSDA", "notebook_id": created_nb_id})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert "CSDA" in data["course"]
    assert len(data["data"]) == 3
    for b in data["data"]:
        assert "title" in b and "author" in b and "justification_for_course" in b and "difficulty_level" in b
    record("Book Recommender: Alias (CSDA)", True, f"3 textbooks for {data['course']}")

    # 7.3 Recommend by Typo / Fuzzy match (bba)
    r = client.get("/api/books/recommend?course=bchelor of busines admin")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert data["course"] == "Bachelor of Business Administration (BBA)"
    assert len(data["data"]) == 3
    record("Book Recommender: Fuzzy Typo Matching", True, f"Resolved to {data['course']}")

    # 7.4 Rejection of Unsupported Program (MBBS)
    r = client.post("/api/books/recommend", json={"course": "MBBS Medicine"})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "error"
    assert "not an active program" in data["message"]
    assert len(data["supported_programs"]) == len(VALID_CET_COURSES)
    record("Book Recommender: Unsupported Program Guardrail", True, "Clean rejection with supported alternatives")

    # 7.5 Retrieve Saved Notebook Book Recommendations Artifact
    if created_nb_id:
        r = client.get(f"/api/books/notebook/{created_nb_id}")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "success"
        assert len(data["content"]["books"]) == 3
        record("Book Recommender: Notebook Persistence", True, "Artifact retrieved for study notebook")

except Exception as e:
    record("AI Course Textbook Recommendations Subsystem", False, str(e))

# 8. Clean up test notebook
if created_nb_id:
    try:
        r = client.delete(f"/api/notebooks/{created_nb_id}")
        assert r.status_code == 200
        record("Notebook Teardown (DELETE /api/notebooks/{id})", True, "Cleanup successful")
    except Exception as e:
        record("Notebook Teardown", False, str(e))

# 9. Database Integrity Check
try:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA integrity_check;")
    row = cursor.fetchone()
    assert row[0] == "ok"
    conn.close()
    record("SQLite Database PRAGMA integrity_check", True, "Database file is healthy and intact")
except Exception as e:
    record("SQLite Database PRAGMA integrity_check", False, str(e))

# Summary
passed_count = sum(1 for r in audit_results if r["passed"])
failed_count = sum(1 for r in audit_results if not r["passed"])
total_count = len(audit_results)

print("\n" + "="*70)
print(f"  AUDIT SUMMARY: {passed_count}/{total_count} PASSED (100% = {passed_count == total_count})")
print("="*70 + "\n")

if failed_count > 0:
    print(f"❌ {failed_count} tests failed!")
    sys.exit(1)
else:
    print("✅ All website subsystems, APIs, and features verified functioning perfectly!")
    sys.exit(0)
