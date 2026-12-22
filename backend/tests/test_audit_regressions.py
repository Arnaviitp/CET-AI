"""
Regression tests covering the full project audit fixes:
  1. Mock Viva Voce, Concept Mind Map, and Exam Readiness work on sample/fresh notebook IDs (no 404).
  2. Book Recommender exposes all 12 programs (incl. MS & MCA) and rejects false-positive substrings.
  3. Anki card sanitization escapes HTML tags (<T>, a < b) while preserving line breaks.
  4. Rate limiter protects SSE streams, viva, mindmap, readiness, and book recommendations,
     while leaving cache stats/clear and Anki export unprotected.
  5. Deleting a document actually removes the physical PDF from backend/uploads/.
  6. Manual artifact save returns a non-empty created_at timestamp.
"""

import io
import os
import uuid
import fitz
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from backend.main import app
from backend.config import settings
from backend.database import init_db, delete_notebook_db, get_document
from backend.middleware.rate_limiter import RateLimiterMiddleware
from backend.services.anki_service import _sanitize_for_anki
from backend.services.book_recommender_service import book_recommender_service
from backend.services.llm_service import llm_service


init_db()
client = TestClient(app)


def _make_sample_pdf(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(fitz.Point(50, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_viva_mindmap_readiness_on_fresh_sample_notebook():
    nb_id = f"nb-audit-{uuid.uuid4().hex[:8]}"
    try:
        with patch.object(llm_service, "generate_completion", side_effect=RuntimeError("offline fallback test")):
            # Mock Viva Question (pass sample institutional doc_id so pages resolve cleanly)
            res_q = client.post(
                f"/api/notebooks/{nb_id}/study/viva/question",
                json={"document_id": "doc-aics-curriculum", "previous_turns": []},
            )
            assert res_q.status_code == 200, res_q.text
            q_data = res_q.json()
            assert "question" in q_data and q_data["question"]
            assert "context_hint" in q_data and q_data["context_hint"]
            assert "topic" in q_data and q_data["topic"]

            # Mock Viva Evaluate
            res_eval = client.post(
                f"/api/notebooks/{nb_id}/study/viva/evaluate",
                json={
                    "document_id": "doc-aics-curriculum",
                    "question": q_data["question"],
                    "student_answer": "Under NEP 2020 the BS AICS program uses progressive credit milestones at 40, 80, 120, and 160 credits.",
                    "target_points": q_data.get("target_points", []),
                    "turn_number": 1,
                },
            )
            assert res_eval.status_code == 200, res_eval.text
            e_data = res_eval.json()
            assert 0 <= e_data["correctness_score"] <= 10
            assert 0 <= e_data["depth_score"] <= 10
            assert 0 <= e_data["clarity_score"] <= 10
            assert 0 <= e_data["overall_score"] <= 10
            assert "feedback" in e_data and e_data["feedback"]
            assert isinstance(e_data["missing_concepts"], list)

            # Concept Mind Map
            res_map = client.post(
                f"/api/notebooks/{nb_id}/study/mindmap",
                json={"document_id": "doc-aics-curriculum"},
            )
            assert res_map.status_code == 200, res_map.text
            m_data = res_map.json()
            assert len(m_data["nodes"]) >= 1
            assert isinstance(m_data["links"], list)

            # Exam Readiness Cockpit
            res_ready = client.post(
                f"/api/notebooks/{nb_id}/study/readiness",
                json={"document_id": "doc-aics-curriculum"},
            )
            assert res_ready.status_code == 200, res_ready.text
            r_data = res_ready.json()
            assert 0 <= r_data["overall_readiness"] <= 100
            assert len(r_data["cognitive_axes"]) >= 5
            assert isinstance(r_data["topics"], list)
            assert len(r_data["remediation_steps"]) >= 1
    finally:
        delete_notebook_db(nb_id)


def test_book_recommender_12_courses_and_no_false_positives():
    res = client.get("/api/books/courses")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 12
    names = [c["name"] for c in data["courses"]]
    assert "Master of Science (MS)" in names
    assert "Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna" in names

    # False-positive inputs must NOT match MS/BS/CSDA/etc.
    for invalid_query in ["Algorithms", "Films", "History", "A"]:
        assert book_recommender_service.validate_course_input(invalid_query) is None, (
            f"Unexpected match for invalid course '{invalid_query}'"
        )

    # Legitimate queries still match properly
    assert book_recommender_service.validate_course_input("MS") == "Master of Science (MS)"
    assert "MCA" in book_recommender_service.validate_course_input("MCA")
    assert "CSDA" in book_recommender_service.validate_course_input("CSDA")


def test_anki_sanitize_escapes_html_and_preserves_newlines():
    raw = "std::vector<T> where a < b && c > d\nLine 2\n\nPara 2"
    sanitized = _sanitize_for_anki(raw)
    assert "&lt;T&gt;" in sanitized
    assert "a &lt; b" in sanitized
    assert "c &gt; d" in sanitized
    assert "<br><br>Para 2" in sanitized
    assert "<br>Line 2" in sanitized


def test_rate_limiter_target_routes():
    limiter = RateLimiterMiddleware(app=app, requests_per_minute=60)
    # Protected generative routes
    for path in [
        "/api/chat",
        "/api/chat/stream",
        "/api/books/recommend",
        "/api/notebooks/nb-1/chat",
        "/api/notebooks/nb-1/chat/stream",
        "/api/notebooks/nb-1/study/summary",
        "/api/notebooks/nb-1/study/quiz",
        "/api/notebooks/nb-1/study/flashcards",
        "/api/notebooks/nb-1/study/guide",
        "/api/notebooks/nb-1/study/viva/question",
        "/api/notebooks/nb-1/study/viva/evaluate",
        "/api/notebooks/nb-1/study/mindmap",
        "/api/notebooks/nb-1/study/readiness",
    ]:
        assert limiter.is_rate_limited_path(path) is True, f"Expected rate limit on {path}"

    # Unprotected utility / read / export routes
    for path in [
        "/api/chat/cache/stats",
        "/api/chat/cache/clear",
        "/api/notebooks/nb-1/study/flashcards/export",
        "/api/notebooks",
        "/api/health",
    ]:
        assert limiter.is_rate_limited_path(path) is False, f"Did not expect rate limit on {path}"


def test_document_delete_removes_physical_pdf_file():
    nb_id = f"test-cleanup-{uuid.uuid4().hex[:8]}"
    pdf_bytes = _make_sample_pdf("Temporary cleanup verification PDF document content.")
    try:
        upload_res = client.post(
            f"/api/notebooks/{nb_id}/documents/upload",
            files={"file": ("cleanup_check.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        )
        assert upload_res.status_code == 201, upload_res.text
        doc_id = upload_res.json()["document_id"]
        doc_record = get_document(doc_id)
        assert doc_record is not None

        disk_path = settings.UPLOADS_DIR / doc_record["file_path"]
        assert os.path.isfile(disk_path), f"Expected uploaded file at {disk_path}"

        del_res = client.delete(f"/api/notebooks/{nb_id}/documents/{doc_id}")
        assert del_res.status_code == 200
        assert not os.path.exists(disk_path), f"Expected physical PDF {disk_path} to be removed on delete"
    finally:
        delete_notebook_db(nb_id)


def test_save_artifact_returns_non_empty_timestamp():
    nb_id = f"test-artifact-ts-{uuid.uuid4().hex[:8]}"
    try:
        res = client.post(
            f"/api/notebooks/{nb_id}/artifacts",
            json={"artifact_type": "summary", "content": {"executiveSummary": "Timestamp check"}},
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["created_at"] and len(data["created_at"]) > 5
    finally:
        delete_notebook_db(nb_id)
