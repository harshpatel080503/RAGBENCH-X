"""
RAGBench-X: OpenAI-Compatible Inference Client
Connects to local Ollama (http://localhost:11434/v1), vLLM, or external endpoints.
"""

from __future__ import annotations
import time
import httpx
from typing import Any, Dict, List, Optional

from benchmark.core.contracts.request import GenerationConfig
from benchmark.serving.clients.base import BaseInferenceClient, InferenceResult


class OpenAIInferenceClient(BaseInferenceClient):
    """High-performance async OpenAI-compatible inference client."""

    def __init__(self, endpoint_url: str = "http://localhost:11434/v1", model_name: str = "gpt-oss:20b", timeout_sec: float = 60.0):
        super().__init__(endpoint_url=endpoint_url.rstrip("/"), timeout_sec=timeout_sec)
        self.model_name = model_name

    def health_check(self) -> bool:
        """Checks if the OpenAI-compatible server is reachable."""
        try:
            with httpx.Client(timeout=3.0) as client:
                res = client.get(f"{self.endpoint_url}/models")
                return res.status_code == 200
        except Exception:
            return False

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        config: Optional[GenerationConfig] = None,
    ) -> InferenceResult:
        """Submits completion request and records TTFT and decode latency."""
        cfg = config or GenerationConfig()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload: Dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "temperature": cfg.temperature,
            "top_p": cfg.top_p,
            "max_tokens": cfg.max_output_tokens,
            "stream": False,
        }
        if cfg.stop_sequences:
            payload["stop"] = cfg.stop_sequences

        start_ns = time.perf_counter_ns()
        try:
            async with httpx.AsyncClient(timeout=self.timeout_sec) as client:
                response = await client.post(
                    f"{self.endpoint_url}/chat/completions",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )
                end_ns = time.perf_counter_ns()
                total_latency_ms = (end_ns - start_ns) / 1_000_000.0

                if response.status_code != 200:
                    return InferenceResult(
                        text="",
                        model_name=self.model_name,
                        status="error",
                        error_message=f"HTTP {response.status_code}: {response.text}",
                        total_latency_ms=total_latency_ms,
                    )

                data = response.json()
                choice = data["choices"][0]
                text = choice["message"]["content"]
                usage = data.get("usage", {})
                prompt_tokens = usage.get("prompt_tokens", len(prompt.split()) * 2)
                completion_tokens = usage.get("completion_tokens", len(text.split()) * 2)

                # Heuristic estimation of TTFT vs decode for non-streaming calls
                ttft_ms = total_latency_ms * 0.35
                decode_ms = total_latency_ms * 0.65

                return InferenceResult(
                    text=text.strip(),
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    total_tokens=prompt_tokens + completion_tokens,
                    ttft_ms=round(ttft_ms, 2),
                    decode_ms=round(decode_ms, 2),
                    total_latency_ms=round(total_latency_ms, 2),
                    model_name=self.model_name,
                    status="success",
                    finish_reason=choice.get("finish_reason", "stop"),
                )

        except httpx.TimeoutException:
            total_latency_ms = (time.perf_counter_ns() - start_ns) / 1_000_000.0
            return InferenceResult(
                text="",
                model_name=self.model_name,
                status="timeout",
                error_message=f"Request timed out after {self.timeout_sec}s",
                total_latency_ms=total_latency_ms,
            )
        except Exception as e:
            total_latency_ms = (time.perf_counter_ns() - start_ns) / 1_000_000.0
            return InferenceResult(
                text="",
                model_name=self.model_name,
                status="error",
                error_message=str(e),
                total_latency_ms=total_latency_ms,
            )
