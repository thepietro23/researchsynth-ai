"""
Simple in-memory TTL cache for arXiv search results.
Prevents the same topic from hitting the arXiv API repeatedly within a session.

Usage:
    from utils.cache import search_cache

    cached = search_cache.get("transformers")
    if cached is None:
        result = search_arxiv("transformers")
        search_cache.set("transformers", result)
"""

import time
from threading import Lock


class TTLCache:
    """
    Thread-safe in-memory cache with time-to-live expiry.

    Args:
        ttl_seconds: How long entries live before expiring (default 30 min)
        max_size:    Maximum number of entries (LRU eviction)
    """

    def __init__(self, ttl_seconds: int = 1800, max_size: int = 100):
        self._store: dict[str, tuple[float, object]] = {}
        self._ttl = ttl_seconds
        self._max_size = max_size
        self._lock = Lock()

    def get(self, key: str):
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            timestamp, value = entry
            if time.time() - timestamp > self._ttl:
                del self._store[key]
                return None
            return value

    def set(self, key: str, value):
        with self._lock:
            if len(self._store) >= self._max_size:
                # Evict oldest entry
                oldest_key = min(self._store, key=lambda k: self._store[k][0])
                del self._store[oldest_key]
            self._store[key] = (time.time(), value)

    def invalidate(self, key: str):
        with self._lock:
            self._store.pop(key, None)

    def clear(self):
        with self._lock:
            self._store.clear()

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._store)

    def stats(self) -> dict:
        with self._lock:
            now = time.time()
            active = sum(1 for ts, _ in self._store.values() if now - ts <= self._ttl)
            return {"total_entries": len(self._store), "active_entries": active, "ttl_seconds": self._ttl}


# Singleton instances
search_cache = TTLCache(ttl_seconds=1800, max_size=200)   # arXiv search results (30 min)
rag_cache    = TTLCache(ttl_seconds=300,  max_size=500)   # RAG query results (5 min)
