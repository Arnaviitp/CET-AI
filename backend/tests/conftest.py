"""
Pytest global fixtures for IITP CET AI backend tests.
Ensures in-memory caches and test state are cleanly isolated between tests.
"""

import pytest
from backend.services.cache_service import response_cache

@pytest.fixture(autouse=True)
def reset_in_memory_cache():
    """Flushes in-memory response cache before and after each test."""
    response_cache.clear()
    yield
    response_cache.clear()
