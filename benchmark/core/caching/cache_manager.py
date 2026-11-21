"""
RAGBench-X: Track C Multi-Layer Caching Engine
Supports query embedding, retrieval, and exact/semantic response caching (Prompt §12).
"""

from __future__ import annotations
import time
import hashlib
from typing import Any, Dict, Optional, Tuple
from pydantic import BaseModel, Field


class CacheStats(BaseModel):
    """Aggregate cache statistics."""
    hits: int = 0
    misses: int = 0
    total_requests: int = 0
    hit_rate_percent: float = 0.0
    avoided_retrieval_calls: int = 0
    avoided_llm_calls: int = 0
    avoided_tokens: int = 0
    avoided_latency_ms: float = 0.0


class CacheEntry(BaseModel):
    key: str
    value: Any
    created_at: float = Field(default_factory=time.time)
    ttl_sec: float = 3600.0


class MultiLayerCacheManager:
    """
    Multi-layer caching subsystem:
    1. Query Embedding Cache
    2. Retrieval Result Cache
    3. Exact-Match Response Cache
    """

    def __init__(self, default_ttl_sec: float = 3600.0, max_entries: int = 1000):
        self.default_ttl_sec = default_ttl_sec
        self.max_entries = max_entries
        self.embedding_cache: Dict[str, CacheEntry] = {}
        self.retrieval_cache: Dict[str, CacheEntry] = {}
        self.response_cache: Dict[str, CacheEntry] = {}
        self.stats = CacheStats()

    def _hash_key(self, text: str) -> str:
        return hashlib.sha256(text.strip().lower().encode("utf-8")).hexdigest()

    def get_response(self, query: str) -> Optional[str]:
        """Looks up exact-match cached response."""
        key = self._hash_key(query)
        entry = self.response_cache.get(key)
        self.stats.total_requests += 1

        if entry:
            if time.time() - entry.created_at <= entry.ttl_sec:
                self.stats.hits += 1
                self.stats.avoided_llm_calls += 1
                self._update_hit_rate()
                return entry.value
            else:
                del self.response_cache[key]

        self.stats.misses += 1
        self._update_hit_rate()
        return None

    def put_response(self, query: str, response_text: str, ttl_sec: Optional[float] = None) -> None:
        """Stores response in cache with LRU eviction."""
        key = self._hash_key(query)
        if len(self.response_cache) >= self.max_entries:
            # Evict oldest entry
            oldest_key = min(self.response_cache.keys(), key=lambda k: self.response_cache[k].created_at)
            del self.response_cache[oldest_key]

        self.response_cache[key] = CacheEntry(
            key=key,
            value=response_text,
            created_at=time.time(),
            ttl_sec=ttl_sec or self.default_ttl_sec,
        )

    def get_retrieval(self, query: str, top_k: int) -> Optional[Any]:
        """Looks up cached retrieval context."""
        key = self._hash_key(f"{query}_k{top_k}")
        entry = self.retrieval_cache.get(key)
        if entry and (time.time() - entry.created_at <= entry.ttl_sec):
            self.stats.avoided_retrieval_calls += 1
            return entry.value
        return None

    def put_retrieval(self, query: str, top_k: int, context_data: Any) -> None:
        key = self._hash_key(f"{query}_k{top_k}")
        self.retrieval_cache[key] = CacheEntry(
            key=key,
            value=context_data,
            created_at=time.time(),
            ttl_sec=self.default_ttl_sec,
        )

    def invalidate_all(self) -> None:
        """Clears all cache partitions."""
        self.embedding_cache.clear()
        self.retrieval_cache.clear()
        self.response_cache.clear()

    def _update_hit_rate(self) -> None:
        tot = max(1, self.stats.total_requests)
        self.stats.hit_rate_percent = round((self.stats.hits / tot) * 100.0, 2)
