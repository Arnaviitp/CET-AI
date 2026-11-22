"""
IITP CET AI — AI Response Caching Service
-----------------------------------------
Provides bounded in-memory TTL caching for institutional chatbot responses.
Prevents repeated retrieval and LLM synthesis calls for identical or normalized
academic questions (e.g. attendance criteria, NEP exit rules, fee structures).

Key Guarantees:
  1. Exact/Normalized Query Caching (lowercase, punctuation strip, whitespace collapse).
  2. Provenance Fingerprinting: Cache keys bind to the knowledge-base content hash
     so knowledge-base updates immediately invalidate stale responses.
  3. Thread-Safe LRU eviction: Automatically purges least-recently-used items when
     max capacity is reached.
  4. Non-leakage: User conversation metadata and session IDs are never shared;
     fresh session logging occurs even on cache hits.
  5. Negative Caching Prevention: Failed, unverified, or empty responses are never cached.
"""

import re
import time
import hashlib
import threading
import logging
from collections import OrderedDict
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from ..config import settings
from ..models.schemas import Citation

logger = logging.getLogger(__name__)

def normalize_query(query: str) -> str:
    """
    Safely normalizes student questions before generating cache keys:
      - Converts to lowercase
      - Strips question marks, exclamation marks, and common punctuation
      - Collapses multiple whitespace characters into a single space
    """
    if not query:
        return ""
    normalized = query.lower()
    # Strip common punctuation while preserving alphanumeric characters and intra-word spaces
    normalized = re.sub(r"[?!.,;:\"'’‘“”`~@#$%^&*()_+=\[\]{}|\\/<>]+", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


class KnowledgeBaseFingerprint:
    """Tracks and caches the hash fingerprint of the institutional knowledge base file."""
    def __init__(self):
        self._cached_fingerprint: Optional[str] = None
        self._last_mtime_ns: Optional[int] = None
        self._lock = threading.Lock()

    def get_fingerprint(self) -> str:
        kb_path = settings.KNOWLEDGE_BASE_FILE
        if not kb_path.exists():
            return "kb-missing"

        try:
            stat = kb_path.stat()
            current_mtime = stat.st_mtime_ns

            with self._lock:
                if self._cached_fingerprint and self._last_mtime_ns == current_mtime:
                    return self._cached_fingerprint

                hasher = hashlib.sha256()
                with open(kb_path, "rb") as f:
                    for chunk in iter(lambda: f.read(65536), b""):
                        hasher.update(chunk)
                
                fp = hasher.hexdigest()[:16]
                self._cached_fingerprint = fp
                self._last_mtime_ns = current_mtime
                logger.info(f"Updated knowledge-base fingerprint: {fp}")
                return fp
        except Exception as e:
            logger.warning(f"Error computing knowledge base fingerprint: {e}")
            return "kb-dynamic"


kb_fingerprint_tracker = KnowledgeBaseFingerprint()


def make_cache_key(normalized_query: str, kb_fingerprint: str, document_id: Optional[str] = None) -> str:
    """Builds a collision-resistant SHA-256 cache key."""
    doc_scope = document_id.strip() if document_id else "global"
    raw_key = f"{kb_fingerprint}:{doc_scope}:{normalized_query}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


@dataclass
class CachedResponse:
    response_text: str
    citations: List[Dict[str, Any]]
    confidence: str
    engine: str
    retrieval_count: int
    created_at: float


class ResponseCache:
    """
    Thread-safe, bounded in-memory LRU cache with time-to-live (TTL) expiration.
    """
    def __init__(self, max_size: int = None, ttl_seconds: int = None):
        self.max_size = max_size or settings.CACHE_MAX_SIZE
        self.ttl_seconds = ttl_seconds or settings.CACHE_TTL_SECONDS
        self._cache: OrderedDict[str, CachedResponse] = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0

    def get(
        self,
        query: str,
        kb_fingerprint: str,
        document_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        norm_q = normalize_query(query)
        if not norm_q:
            return None

        key = make_cache_key(norm_q, kb_fingerprint, document_id)

        with self._lock:
            entry = self._cache.get(key)
            if not entry:
                self._misses += 1
                return None

            now = time.time()
            if (now - entry.created_at) > self.ttl_seconds:
                # Expired item
                del self._cache[key]
                self._misses += 1
                return None

            # Hit: update LRU position
            self._cache.move_to_end(key)
            self._hits += 1

            return {
                "response": entry.response_text,
                "citations": [Citation(**c) for c in entry.citations],
                "confidence": entry.confidence,
                "engine": entry.engine,
                "retrieval_count": entry.retrieval_count
            }

    def set(
        self,
        query: str,
        kb_fingerprint: str,
        response_text: str,
        citations: List[Citation],
        confidence: str,
        engine: str,
        retrieval_count: int,
        document_id: Optional[str] = None
    ) -> bool:
        # Never cache failed, empty, or unverified responses
        if not response_text or not response_text.strip() or confidence == "none":
            return False

        norm_q = normalize_query(query)
        if not norm_q:
            return False

        key = make_cache_key(norm_q, kb_fingerprint, document_id)

        with self._lock:
            if key not in self._cache and len(self._cache) >= self.max_size:
                # Evict oldest entry (LRU)
                self._cache.popitem(last=False)

            self._cache[key] = CachedResponse(
                response_text=response_text,
                citations=[c.model_dump() if hasattr(c, "model_dump") else c for c in citations],
                confidence=confidence,
                engine=engine,
                retrieval_count=retrieval_count,
                created_at=time.time()
            )
            return True

    def clear(self):
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0

    def stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "ttl_seconds": self.ttl_seconds,
                "hits": self._hits,
                "misses": self._misses
            }


# Global singleton cache instance for the institutional chatbot
response_cache = ResponseCache()
