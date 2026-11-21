"""
RAGBench-X: Abstract Inference Client & Model Registry
Defines the client contract and model registry for shared inference services.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import time

from benchmark.core.contracts.request import GenerationConfig


class InferenceResult(BaseModel):
    """Normalized output from an inference engine invocation."""
    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    ttft_ms: float = 0.0
    decode_ms: float = 0.0
    total_latency_ms: float = 0.0
    model_name: str
    status: str = "success"  # success, error, timeout
    error_message: Optional[str] = None
    finish_reason: Optional[str] = None


class BaseInferenceClient(ABC):
    """Abstract inference client guaranteeing identical generation behavior across adapters."""

    def __init__(self, endpoint_url: str, timeout_sec: float = 60.0):
        self.endpoint_url = endpoint_url
        self.timeout_sec = timeout_sec

    @abstractmethod
    async def generate(self, prompt: str, system_prompt: Optional[str] = None, config: Optional[GenerationConfig] = None) -> InferenceResult:
        """Asynchronously executes prompt completion."""
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Verifies endpoint availability."""
        pass
