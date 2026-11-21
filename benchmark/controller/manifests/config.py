"""
RAGBench-X: Experiment Configuration & Manifest Schemas
Loads and validates experiment definition YAMLs with cryptographic hashing.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
import hashlib
import json
import yaml
from pathlib import Path

from benchmark.core.contracts.request import GenerationConfig, RetrievalConfig


class WorkloadConfig(BaseModel):
    """Specification of the benchmark dataset and sample slice."""
    dataset_name: str = "hotpotqa_pilot"
    split: str = "dev"
    sample_size: int = Field(default=20, ge=1, le=10000)
    shuffle: bool = True
    random_seed: int = 42
    task_types: List[str] = Field(default_factory=lambda: ["factual_qa", "multi_hop_synthesis"])


class ExperimentMatrix(BaseModel):
    """Matrix of independent experimental variables."""
    frameworks: List[str] = Field(default_factory=lambda: ["native", "langchain"])
    models: List[str] = Field(default_factory=lambda: ["qwen2.5:0.5b"])
    retrieval_depths: List[int] = Field(default_factory=lambda: [1, 3, 5])
    concurrency_levels: List[int] = Field(default_factory=lambda: [1, 4])
    repetitions: int = Field(default=3, ge=1, le=20)
    warmup_requests: int = Field(default=2, ge=0, le=100)


class TelemetryConfig(BaseModel):
    """Configured telemetry collectors and sample rates."""
    collect_host: bool = True
    collect_gpu: bool = True
    sampling_interval_sec: float = 1.0
    power_scope: str = "GPU_ONLY"  # GPU_ONLY, WHOLE_SYSTEM, ESTIMATED
    track_stage_spans: bool = True


class ExperimentConfig(BaseModel):
    """Authoritative experiment configuration document."""
    experiment_id: str
    name: str
    description: str = ""
    track: str = "track_a_standard"  # track_a_standard, track_b_agentic, track_c_caching
    workload: WorkloadConfig = Field(default_factory=WorkloadConfig)
    matrix: ExperimentMatrix = Field(default_factory=ExperimentMatrix)
    retrieval_defaults: RetrievalConfig = Field(default_factory=RetrievalConfig)
    generation_defaults: GenerationConfig = Field(default_factory=GenerationConfig)
    telemetry: TelemetryConfig = Field(default_factory=TelemetryConfig)
    serving_endpoint: str = "http://localhost:11434/v1"
    serving_engine: str = "ollama"  # ollama, vllm, mock, openai
    output_dir: str = "results/runs"

    def compute_config_hash(self) -> str:
        """Computes deterministic SHA-256 hash of configuration."""
        raw_json = json.dumps(self.model_dump(), sort_keys=True)
        return hashlib.sha256(raw_json.encode("utf-8")).hexdigest()

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> ExperimentConfig:
        """Loads and parses an experiment YAML configuration."""
        path = Path(yaml_path)
        if not path.exists():
            raise FileNotFoundError(f"Experiment config not found: {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return cls(**data)

    def to_yaml(self, yaml_path: str | Path) -> None:
        """Serializes the experiment config to YAML."""
        path = Path(yaml_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False, sort_keys=False)
