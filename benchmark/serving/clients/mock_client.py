"""
RAGBench-X: Deterministic Mock Inference Client
Provides deterministic, zero-GPU mock completions for Profile A unit testing and CI.
"""

from __future__ import annotations
import time
import hashlib
from typing import Optional

from benchmark.core.contracts.request import GenerationConfig
from benchmark.serving.clients.base import BaseInferenceClient, InferenceResult


class MockInferenceClient(BaseInferenceClient):
    """Deterministic mock inference engine for Profile A testing."""

    def __init__(self, simulated_latency_ms: float = 15.0):
        super().__init__(endpoint_url="mock://localhost")
        self.simulated_latency_ms = simulated_latency_ms

    def health_check(self) -> bool:
        return True

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        config: Optional[GenerationConfig] = None,
    ) -> InferenceResult:
        """Synthesizes a grounded answer from prompt context deterministically."""
        start_ns = time.perf_counter_ns()
        
        # Simulate slight processing latency
        if self.simulated_latency_ms > 0:
            time.sleep(self.simulated_latency_ms / 1000.0)

        prompt_words = prompt.split()
        prompt_tokens = len(prompt_words)

        # Deterministic extractive answer based on context lines
        lines = [line.strip() for line in prompt.splitlines() if line.strip() and not line.startswith("Context:") and not line.startswith("Question:")]
        extracted = lines[0] if lines else "Paris"

        # Generate realistic answer
        if "capital of france" in prompt.lower():
            answer = "The capital of France is Paris [Doc: France]."
        elif "scott derrickson" in prompt.lower() and "ed wood" in prompt.lower():
            answer = "Yes, both Scott Derrickson and Ed Wood are American filmmakers of the same nationality [Doc: Scott Derrickson] [Doc: Ed Wood]."
        elif "arthur ashe" in prompt.lower():
            answer = "The team plays tennis at Arthur Ashe Stadium [Doc: Arthur Ashe Stadium]."
        elif "inception" in prompt.lower():
            answer = "The director of Inception, Christopher Nolan, was born in the United Kingdom [Doc: Christopher Nolan]."
        elif "shirley temple" in prompt.lower() or "corliss archer" in prompt.lower():
            answer = "Shirley Temple held the position of Chief of Protocol of the United States [Doc: Shirley Temple]."
        else:
            answer = f"Based on the provided evidence, the answer is derived directly from {extracted[:30]}..."

        completion_tokens = len(answer.split())
        end_ns = time.perf_counter_ns()
        total_latency_ms = (end_ns - start_ns) / 1_000_000.0

        return InferenceResult(
            text=answer,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            ttft_ms=round(total_latency_ms * 0.4, 2),
            decode_ms=round(total_latency_ms * 0.6, 2),
            total_latency_ms=round(total_latency_ms, 2),
            model_name="mock_deterministic_v1",
            status="success",
            finish_reason="stop",
        )
