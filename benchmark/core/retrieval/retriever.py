"""
RAGBench-X: Shared Retrieval Service & Budget Enforcement
Provides top-k retrieval, context token budget enforcement, and microsecond stage timing.
"""

from __future__ import annotations
import time
from typing import List, Optional
from pydantic import BaseModel

from benchmark.core.contracts.request import ReplayChunk, RetrievalConfig
from benchmark.core.retrieval.chunker import TextChunk
from benchmark.core.retrieval.vector_store import VectorStore


class RetrievedContext(BaseModel):
    """Packaged context containing retrieved chunks, total tokens, and timings."""
    chunks: List[ReplayChunk]
    context_text: str
    total_tokens: int
    retrieval_latency_ms: float
    retrieval_depth_k: int
    truncated_due_to_budget: bool = False


class SharedRetriever:
    """Shared retrieval service guaranteeing Invariant B across all framework adapters."""

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def retrieve(self, query: str, config: Optional[RetrievalConfig] = None) -> RetrievedContext:
        """
        Executes top-k vector retrieval, applies token budget limits,
        and measures monotonic retrieval duration.
        """
        cfg = config or RetrievalConfig()
        top_k = cfg.top_k
        budget = cfg.context_budget_tokens

        start_time_ns = time.perf_counter_ns()
        search_results = self.vector_store.search(query=query, top_k=top_k)
        retrieval_latency_ms = (time.perf_counter_ns() - start_time_ns) / 1_000_000.0

        retrieved_chunks: List[ReplayChunk] = []
        context_parts: List[str] = []
        current_token_count = 0
        truncated = False

        for rank, (chunk, score) in enumerate(search_results, start=1):
            chunk_tokens = chunk.token_count
            if current_token_count + chunk_tokens > budget:
                truncated = True
                break

            current_token_count += chunk_tokens
            replay_chunk = ReplayChunk(
                chunk_id=chunk.chunk_id,
                document_id=chunk.document_id,
                text=chunk.text,
                retrieval_score=round(score, 4),
                rank=rank,
            )
            retrieved_chunks.append(replay_chunk)
            context_parts.append(f"[{chunk.title}]: {chunk.text}")

        context_text = "\n\n".join(context_parts)

        return RetrievedContext(
            chunks=retrieved_chunks,
            context_text=context_text,
            total_tokens=current_token_count,
            retrieval_latency_ms=round(retrieval_latency_ms, 3),
            retrieval_depth_k=top_k,
            truncated_due_to_budget=truncated,
        )
