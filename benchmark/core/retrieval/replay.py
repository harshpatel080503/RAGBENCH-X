"""
RAGBench-X: Fixed-Evidence Replay Mode
Ensures identical context chunks are injected across all adapters for fair overhead comparison.
"""

from __future__ import annotations
from typing import List

from benchmark.core.contracts.request import BenchmarkRequest, ReplayChunk
from benchmark.core.retrieval.retriever import SharedRetriever


class ReplayManager:
    """Pre-retrieves context chunks to enable Mode 2 (Fixed-Evidence Replay)."""

    def __init__(self, retriever: SharedRetriever):
        self.retriever = retriever

    def prepare_replay_request(self, base_request: BenchmarkRequest) -> BenchmarkRequest:
        """
        Executes retrieval once and returns an immutable request with populated replay_chunks.
        When passed to any adapter, the adapter bypasses retrieval and uses these exact chunks.
        """
        retrieved_context = self.retriever.retrieve(
            query=base_request.question_text,
            config=base_request.retrieval_configuration,
        )

        # Clone request with replay_chunks
        request_dict = base_request.model_dump()
        request_dict["replay_chunks"] = [c.model_dump() for c in retrieved_context.chunks]

        return BenchmarkRequest(**request_dict)
