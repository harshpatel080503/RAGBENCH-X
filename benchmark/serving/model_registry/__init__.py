"""
RAGBench-X: Model Registry
Maintains technical specifications, parameter counts, memory footprints, and feasibility profiles.
"""

from __future__ import annotations
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ModelSpecification(BaseModel):
    """Specification of an evaluated language model."""
    model_id: str
    display_name: str
    family: str  # qwen2.5, llama3, gpt-oss, smollm
    tier: str  # small (1-4B), medium (7-14B), large (20B+)
    parameter_count_b: float
    quantization: str  # fp16, int8, int4, mxfp4
    context_window_tokens: int
    vram_required_mb: float
    supported_profile: str  # PROFILE_A_MOCK, PROFILE_B_LOCAL_GPU, PROFILE_C_HPC
    recommended_serving_engine: str  # ollama, vllm, mock


class ModelRegistry:
    """Registry of benchmark-eligible models across parameter tiers."""

    MODELS: Dict[str, ModelSpecification] = {
        "mock_deterministic": ModelSpecification(
            model_id="mock_deterministic",
            display_name="Deterministic Mock Engine",
            family="mock",
            tier="small",
            parameter_count_b=0.01,
            quantization="none",
            context_window_tokens=8192,
            vram_required_mb=0.0,
            supported_profile="PROFILE_A_MOCK",
            recommended_serving_engine="mock",
        ),
        "qwen2.5:0.5b": ModelSpecification(
            model_id="qwen2.5:0.5b",
            display_name="Qwen 2.5 0.5B Instruct",
            family="qwen2.5",
            tier="small",
            parameter_count_b=0.49,
            quantization="int4",
            context_window_tokens=32768,
            vram_required_mb=850.0,
            supported_profile="PROFILE_B_LOCAL_GPU",
            recommended_serving_engine="ollama",
        ),
        "qwen2.5:1.5b": ModelSpecification(
            model_id="qwen2.5:1.5b",
            display_name="Qwen 2.5 1.5B Instruct",
            family="qwen2.5",
            tier="small",
            parameter_count_b=1.54,
            quantization="int4",
            context_window_tokens=32768,
            vram_required_mb=1600.0,
            supported_profile="PROFILE_B_LOCAL_GPU",
            recommended_serving_engine="ollama",
        ),
        "qwen2.5:7b": ModelSpecification(
            model_id="qwen2.5:7b",
            display_name="Qwen 2.5 7B Instruct",
            family="qwen2.5",
            tier="medium",
            parameter_count_b=7.61,
            quantization="int4",
            context_window_tokens=32768,
            vram_required_mb=5500.0,
            supported_profile="PROFILE_C_HPC",
            recommended_serving_engine="ollama",
        ),
        "gpt-oss:20b": ModelSpecification(
            model_id="gpt-oss:20b",
            display_name="GPT-OSS 20.9B MXFP4",
            family="gptoss",
            tier="large",
            parameter_count_b=20.9,
            quantization="mxfp4",
            context_window_tokens=131072,
            vram_required_mb=14000.0,
            supported_profile="PROFILE_C_HPC",
            recommended_serving_engine="ollama",
        ),
    }

    @classmethod
    def get(cls, model_id: str) -> Optional[ModelSpecification]:
        return cls.MODELS.get(model_id)

    @classmethod
    def list_all(cls) -> List[ModelSpecification]:
        return list(cls.MODELS.values())

    @classmethod
    def get_by_profile(cls, profile: str) -> List[ModelSpecification]:
        return [m for m in cls.MODELS.values() if m.supported_profile == profile]
