"""
Unit tests for Track C: Multi-Layer Caching Engine.
Verifies hit/miss accounting, avoided calls, and LRU eviction.
"""

import pytest
from benchmark.core.caching.cache_manager import MultiLayerCacheManager


def test_response_cache_hit_and_miss():
    cache = MultiLayerCacheManager(default_ttl_sec=3600.0, max_entries=5)

    # 1. Miss
    q1 = "What is the capital of France?"
    val1 = cache.get_response(q1)
    assert val1 is None
    assert cache.stats.misses == 1
    assert cache.stats.hits == 0

    # 2. Put and Hit
    cache.put_response(q1, "Paris")
    val2 = cache.get_response(q1)
    assert val2 == "Paris"
    assert cache.stats.hits == 1
    assert cache.stats.avoided_llm_calls == 1
    assert cache.stats.hit_rate_percent == 50.0  # 1 hit out of 2 requests


def test_cache_lru_eviction():
    cache = MultiLayerCacheManager(default_ttl_sec=3600.0, max_entries=2)

    cache.put_response("q1", "ans1")
    cache.put_response("q2", "ans2")
    assert len(cache.response_cache) == 2

    # Put third item -> should evict q1 (oldest)
    cache.put_response("q3", "ans3")
    assert len(cache.response_cache) == 2
    assert cache.get_response("q1") is None
    assert cache.get_response("q2") == "ans2"
    assert cache.get_response("q3") == "ans3"


def test_retrieval_cache():
    cache = MultiLayerCacheManager()
    q = "Arthur Ashe"
    data = [{"chunk_id": "c1", "text": "tennis"}]

    assert cache.get_retrieval(q, top_k=3) is None
    cache.put_retrieval(q, top_k=3, context_data=data)

    ret = cache.get_retrieval(q, top_k=3)
    assert ret == data
    assert cache.stats.avoided_retrieval_calls == 1
