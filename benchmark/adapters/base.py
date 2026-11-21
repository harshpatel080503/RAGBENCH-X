"""
RAGBench-X: Abstract Framework Adapter Interface
Enforces Invariant A (Functional Comparability) across all RAG and Agentic implementations.
"""

from __future__ import annotations
from abc import ABC, abstractmethod

from benchmark.core.contracts.request import BenchmarkRequest
from benchmark.core.contracts.response import BenchmarkResponse
from benchmark.core.retrieval.retriever import SharedRetriever
from benchmark.serving.clients.base import BaseInferenceClient


class BaseAdapter(ABC):
    """Abstract contract that every evaluated framework pipeline must implement."""

    def __init__(self, retriever: SharedRetriever, inference_client: BaseInferenceClient):
        self.retriever = retriever
        self.inference_client = inference_client

    @property
    @abstractmethod
    def framework_name(self) -> str:
        """Unique identifier for the framework."""
        pass

    @abstractmethod
    async def run(self, request: BenchmarkRequest) -> BenchmarkResponse:
        """
        Executes the assigned benchmark request using shared retrieval and inference.
        Captures microsecond stage spans and returns a normalized BenchmarkResponse.
        """
        pass
