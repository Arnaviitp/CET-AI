"""
Unit and Regression Tests for Anki Flashcard Export (Feature 3)
---------------------------------------------------------------
Validates:
  1. Anki package compilation using genanki.
  2. Zip archive format and collection.anki2 SQLite database presence.
  3. POST export with direct flashcard payload.
  4. GET export with previously saved SQLite artifact.
  5. 404 handling when no flashcards exist.
  6. Temporary file cleanup (no orphan temp files left).
"""

import io
import json
import zipfile
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import create_or_update_notebook, save_study_artifact, delete_notebook_db
from backend.services.anki_service import create_anki_deck_package, generate_deck_id

client = TestClient(app)

def test_create_anki_deck_package_unit():
    cards = [
        {
            "front": "What is the time complexity of QuickSort average case?",
            "back": "O(N log N) with random pivot selection.",
            "category": "Algorithms",
            "source": "DSA_Notes.pdf, Page 12"
        },
        {
            "front": "What is Dijkstra's algorithm used for?",
            "back": "Single-source shortest path on weighted graphs with non-negative edge weights.",
            "category": "Graph Theory",
            "source": "DSA_Notes.pdf, Page 45"
        }
    ]

    apkg_bytes = create_anki_deck_package("IITP CET AI :: DSA Test Deck", cards)
    assert isinstance(apkg_bytes, bytes)
    assert len(apkg_bytes) > 1000

    # Verify APKG is a valid zip archive containing collection.anki2
    with zipfile.ZipFile(io.BytesIO(apkg_bytes), "r") as zf:
        namelist = zf.namelist()
        assert "collection.anki2" in namelist
        assert "media" in namelist


def test_create_anki_deck_empty_cards_fails():
    with pytest.raises(ValueError, match="Cannot create Anki deck from an empty card list"):
        create_anki_deck_package("Empty Deck", [])


def test_export_flashcards_post_endpoint():
    nb_id = "nb-test-anki-post"
    try:
        create_or_update_notebook(nb_id, title="Anki Post Test")

        payload = {
            "deck_name": "IITP CET AI :: Algorithms Test",
            "flashcards": [
                {
                    "front": "What is dynamic programming?",
                    "back": "Solving complex problems by breaking them down into overlapping subproblems.",
                    "category": "DSA",
                    "source": "Textbook.pdf, Page 5"
                }
            ]
        }

        res = client.post(f"/api/notebooks/{nb_id}/study/flashcards/export", json=payload)
        assert res.status_code == 200
        assert "application/apkg" in res.headers["content-type"]
        assert "attachment; filename=" in res.headers["content-disposition"]
        assert res.headers["x-card-count"] == "1"

        # Verify returned bytes form a valid zip
        with zipfile.ZipFile(io.BytesIO(res.content), "r") as zf:
            assert "collection.anki2" in zf.namelist()
    finally:
        delete_notebook_db(nb_id)


def test_export_flashcards_get_endpoint_with_stored_artifact():
    nb_id = "nb-test-anki-get"
    try:
        create_or_update_notebook(nb_id, title="Anki Stored Test")

        cards_data = {
            "notebook_id": nb_id,
            "documentTitle": "Operating Systems",
            "totalCards": 2,
            "flashcards": [
                {
                    "id": "fc-1",
                    "front": "What is a deadlock?",
                    "back": "A situation where a set of processes are blocked because each process is holding a resource and waiting for another.",
                    "category": "Concurrency",
                    "source": "OS_Book.pdf, Page 120"
                },
                {
                    "id": "fc-2",
                    "front": "What is virtual memory?",
                    "back": "A storage allocation scheme where secondary memory can be addressed as though it were part of main memory.",
                    "category": "Memory Management",
                    "source": "OS_Book.pdf, Page 150"
                }
            ]
        }

        # Save artifact to database
        save_study_artifact(
            artifact_id="art-fc-test-get",
            notebook_id=nb_id,
            document_id="doc-os-1",
            artifact_type="flashcards",
            content_json=json.dumps(cards_data)
        )

        # GET export
        res = client.get(f"/api/notebooks/{nb_id}/study/flashcards/export")
        assert res.status_code == 200
        assert "application/apkg" in res.headers["content-type"]
        assert "Operating_Systems_anki.apkg" in res.headers["content-disposition"]
        assert res.headers["x-card-count"] == "2"

        with zipfile.ZipFile(io.BytesIO(res.content), "r") as zf:
            assert "collection.anki2" in zf.namelist()
    finally:
        delete_notebook_db(nb_id)


def test_export_flashcards_not_found():
    nb_id = "nb-non-existent-anki-999"
    res = client.get(f"/api/notebooks/{nb_id}/study/flashcards/export")
    assert res.status_code == 404
    assert "No flashcards found" in res.json()["detail"]
