"""
Unit and Regression Tests for AI Response Caching (Feature 2)
------------------------------------------------------------
Validates:
  1. Safe query normalization (casing, punctuation, whitespaces).
  2. Cache hit and miss flow and X-Cache headers.
  3. TTL expiration.
  4. Bounded capacity and LRU eviction.
  5. Knowledge base fingerprint binding & invalidation.
  6. Non-leakage: Separate session and message logging on cache hits.
  7. Negative caching prevention (unverified answers not cached).
"""

import time
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.services.cache_service import (
    ResponseCache,
    normalize_query,
    make_cache_key,
    response_cache,
    kb_fingerprint_tracker
)
from backend.models.schemas import Citation
from backend.database import get_session_messages

client = TestClient(app)

def test_query_normalization():
    assert normalize_query("What is the attendance policy?") == "what is the attendance policy"
    assert normalize_query("  WHAT IS THE   ATTENDANCE POLICY???  ") == "what is the attendance policy"
    assert normalize_query("What is the attendance policy, at IIT Patna?!") == "what is the attendance policy at iit patna"
    assert normalize_query("") == ""
    assert normalize_query("   ") == ""


def test_cache_set_and_get():
    cache = ResponseCache(max_size=10, ttl_seconds=60)
    fp = "test-fp-1234"
    citations = [
        Citation(
            doc_title="Academic Regulations",
            source_url="https://cet.iitp.ac.in/rules",
            page=1,
            retrieval_date="2026-10-15",
            label="Regulations",
            snippet="75% attendance is required."
        )
    ]
    
    # Miss initially
    assert cache.get("What is attendance?", fp) is None

    # Store
    stored = cache.set(
        query="What is attendance?",
        kb_fingerprint=fp,
        response_text="75% minimum attendance is strictly mandatory.",
        citations=citations,
        confidence="high",
        engine="gemini-3.5-flash-lite",
        retrieval_count=1
    )
    assert stored is True

    # Hit with same query
    hit1 = cache.get("What is attendance?", fp)
    assert hit1 is not None
    assert "75% minimum attendance" in hit1["response"]
    assert len(hit1["citations"]) == 1
    assert hit1["confidence"] == "high"

    # Hit with normalized variation (extra whitespace, casing, question marks)
    hit2 = cache.get("  what IS attendance???  ", fp)
    assert hit2 is not None
    assert hit2["response"] == hit1["response"]


def test_cache_ttl_expiration():
    # Cache with 0.1 second TTL
    cache = ResponseCache(max_size=10, ttl_seconds=0.1)
    fp = "fp-ttl"
    cache.set(
        query="Quick question",
        kb_fingerprint=fp,
        response_text="Fast answer",
        citations=[],
        confidence="high",
        engine="test-engine",
        retrieval_count=1
    )

    # Immediate access works
    assert cache.get("Quick question", fp) is not None

    # Sleep beyond TTL
    time.sleep(0.15)

    # Should expire and return None
    assert cache.get("Quick question", fp) is None
    stats = cache.stats()
    assert stats["size"] == 0


def test_cache_lru_eviction():
    # Cache with max_size 3
    cache = ResponseCache(max_size=3, ttl_seconds=60)
    fp = "fp-lru"

    for i in range(1, 4):
        cache.set(f"query {i}", fp, f"ans {i}", [], "high", "test", 1)

    assert cache.stats()["size"] == 3

    # Access query 1 to make it recently used
    assert cache.get("query 1", fp) is not None

    # Add 4th item; oldest non-accessed should be query 2
    cache.set("query 4", fp, "ans 4", [], "high", "test", 1)
    assert cache.stats()["size"] == 3

    # query 1 should still be present
    assert cache.get("query 1", fp) is not None
    # query 2 should be evicted
    assert cache.get("query 2", fp) is None
    # query 3 and 4 present
    assert cache.get("query 3", fp) is not None
    assert cache.get("query 4", fp) is not None


def test_cache_knowledge_base_invalidation():
    cache = ResponseCache(max_size=10, ttl_seconds=60)
    fp_v1 = "fp-version-1"
    fp_v2 = "fp-version-2"

    cache.set("attendance rule", fp_v1, "Version 1 Answer", [], "high", "test", 1)

    # Hits on v1
    assert cache.get("attendance rule", fp_v1) is not None

    # Misses on v2 because fingerprint changed
    assert cache.get("attendance rule", fp_v2) is None


def test_unverified_responses_not_cached():
    cache = ResponseCache(max_size=10, ttl_seconds=60)
    fp = "fp-test"

    # Confidence "none" should never be cached
    stored = cache.set("unsupported topic", fp, "I don't know", [], "none", "test", 0)
    assert stored is False
    assert cache.get("unsupported topic", fp) is None


def test_api_chat_caching_endpoint():
    # Clear cache before test
    client.post("/api/chat/cache/clear")

    query = "What is the attendance policy at IIT Patna?"
    
    # 1. First call: Cache MISS
    res1 = client.post("/api/chat", json={"query": query})
    assert res1.status_code == 200
    assert res1.headers.get("x-cache") == "MISS"
    data1 = res1.json()
    assert "response" in data1
    session_id_1 = data1["session_id"]

    # 2. Second call with exact query: Cache HIT
    res2 = client.post("/api/chat", json={"query": query})
    assert res2.status_code == 200
    assert res2.headers.get("x-cache") == "HIT"
    data2 = res2.json()
    assert data2["response"] == data1["response"]
    assert "cached" in data2["engine"]
    # Verify session ID is not leaked or identical unless requested
    assert data2["session_id"] != session_id_1

    # 3. Third call with normalized punctuation variation: Cache HIT
    res3 = client.post("/api/chat", json={"query": "  what is the attendance policy at IIT Patna???  "})
    assert res3.status_code == 200
    assert res3.headers.get("x-cache") == "HIT"

    # Verify session isolation in SQLite database
    session_1_msgs = get_session_messages(session_id_1)
    session_2_msgs = get_session_messages(data2["session_id"])
    assert len(session_1_msgs) == 2  # user + assistant
    assert len(session_2_msgs) == 2  # user + assistant
    assert session_1_msgs[0]["session_id"] == session_id_1
    assert session_2_msgs[0]["session_id"] == data2["session_id"]

    # 4. Check cache statistics endpoint
    stats_res = client.get("/api/chat/cache/stats")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["hits"] >= 2
    assert stats["misses"] >= 1
