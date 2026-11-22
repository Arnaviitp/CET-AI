"""
Unit and Regression Tests for Real-Time SSE Response Streaming (Feature 1)
--------------------------------------------------------------------------
Validates:
  1. POST /api/chat/stream returns text/event-stream.
  2. Structured event sequence: 'token' -> 'sources' -> 'done'.
  3. JSON payload integrity within 'data: ...'.
  4. Integration with response caching (stream yields cached content on hit).
  5. POST /api/notebooks/{id}/chat/stream notebook document streaming.
  6. Input validation (empty query, excess length -> HTTP 400).
  7. SQLite logging integrity of complete streamed message.
"""

import json
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import get_session_messages, create_or_update_notebook, delete_notebook_db

client = TestClient(app)

def parse_sse_events(raw_text: str):
    """Parses raw Server-Sent Events text into structured (event_type, json_data) pairs."""
    events = []
    current_event = None
    current_data = []

    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            if current_event and current_data:
                combined_data = "\n".join(current_data)
                try:
                    parsed_json = json.loads(combined_data)
                except Exception:
                    parsed_json = combined_data
                events.append((current_event, parsed_json))
            current_event = None
            current_data = []
            continue

        if line.startswith("event: "):
            current_event = line[7:].strip()
        elif line.startswith("data: "):
            current_data.append(line[6:].strip())

    if current_event and current_data:
        combined_data = "\n".join(current_data)
        try:
            parsed_json = json.loads(combined_data)
        except Exception:
            parsed_json = combined_data
        events.append((current_event, parsed_json))

    return events


def test_chat_stream_validation():
    # Empty query -> 400
    res = client.post("/api/chat/stream", json={"query": "   "})
    assert res.status_code == 400

    # Over 1000 chars -> 400
    res = client.post("/api/chat/stream", json={"query": "a" * 1005})
    assert res.status_code == 400


def test_chat_stream_institutional_flow():
    # Clear cache to guarantee a live/generation turn
    client.post("/api/chat/cache/clear")

    query = "What is the minimum attendance requirement at IIT Patna?"
    res = client.post("/api/chat/stream", json={"query": query})
    assert res.status_code == 200
    assert "text/event-stream" in res.headers["content-type"]

    events = parse_sse_events(res.text)
    event_types = [e[0] for e in events]

    # Verify expected events exist
    assert "token" in event_types, "Stream must emit at least one 'token' event"
    assert "sources" in event_types, "Stream must emit 'sources' event"
    assert "done" in event_types, "Stream must emit 'done' event"

    # Verify token texts accumulate
    tokens = [e[1]["text"] for e in events if e[0] == "token"]
    full_text = "".join(tokens)
    assert len(full_text) > 20
    assert "75%" in full_text or "attendance" in full_text.lower()

    # Verify sources event
    sources_event = next(e[1] for e in events if e[0] == "sources")
    assert "citations" in sources_event

    # Verify done event metadata
    done_event = next(e[1] for e in events if e[0] == "done")
    assert "session_id" in done_event
    assert "engine" in done_event
    assert done_event["verified"] is True

    # Verify that the full text was persisted in SQLite
    session_id = done_event["session_id"]
    db_messages = get_session_messages(session_id)
    assert len(db_messages) == 2
    asst_msg = next(m for m in db_messages if m["sender"] == "assistant")
    assert len(asst_msg["content"]) > 20


def test_chat_stream_cached_replay():
    query = "What is the minimum attendance requirement at IIT Patna?"
    # Prime the cache with an initial query
    res_init = client.post("/api/chat", json={"query": query})
    assert res_init.status_code == 200

    # Replay via streaming endpoint: verify cache HIT
    res = client.post("/api/chat/stream", json={"query": query})
    assert res.status_code == 200
    assert res.headers.get("x-cache") == "HIT"

    events = parse_sse_events(res.text)
    event_types = [e[0] for e in events]
    assert "token" in event_types
    assert "sources" in event_types
    assert "done" in event_types

    done_event = next(e[1] for e in events if e[0] == "done")
    assert done_event.get("cached") is True


def test_notebook_chat_stream():
    nb_id = "nb-test-streaming"
    try:
        create_or_update_notebook(nb_id, title="Streaming Test Notebook", description="Testing SSE")

        query = "Summarize the key objectives of this course."
        res = client.post(f"/api/notebooks/{nb_id}/chat/stream", json={"query": query})
        assert res.status_code == 200
        assert "text/event-stream" in res.headers["content-type"]

        events = parse_sse_events(res.text)
        event_types = [e[0] for e in events]

        assert "token" in event_types
        assert "sources" in event_types
        assert "done" in event_types

        done_event = next(e[1] for e in events if e[0] == "done")
        assert done_event["notebook_id"] == nb_id
    finally:
        delete_notebook_db(nb_id)
