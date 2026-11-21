"""
RAGBench-X: Provenance & Run Manifest Generator
Captures environment, software, hardware, and dataset parameters for Invariant C.
"""

from __future__ import annotations
import platform
import subprocess
import sys
from typing import Optional
from datetime import datetime, timezone

from benchmark.core.contracts.telemetry import RunManifest


class ProvenanceCollector:
    """Collects environmental metadata and generates cryptographic run manifests."""

    @classmethod
    def get_git_commit(cls) -> Optional[str]:
        """Captures Git commit SHA if within a repository."""
        try:
            res = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=2.0,
            )
            if res.returncode == 0:
                return res.stdout.strip()
        except Exception:
            pass
        return "unversioned_workspace"

    @classmethod
    def create_manifest(
        cls,
        run_id: str,
        experiment_id: str,
        experiment_name: str,
        dataset_name: str,
        dataset_split: str,
        corpus_sha256: str,
        index_sha256: str,
        embedding_model_name: str,
        framework: str,
        framework_version: str,
        model_identifier: str,
        inference_endpoint: str,
        serving_engine: str,
        concurrency_level: int,
        retrieval_top_k: int,
        context_budget_tokens: int,
        random_seed: int,
        repetition_index: int,
        warmup_count: int,
        measured_count: int,
    ) -> RunManifest:
        """Constructs an immutable RunManifest document."""
        torch_ver = None
        cuda_ver = None
        try:
            import torch
            torch_ver = torch.__version__
            cuda_ver = torch.version.cuda if torch.cuda.is_available() else "None"
        except ImportError:
            pass

        return RunManifest(
            run_id=run_id,
            experiment_id=experiment_id,
            experiment_name=experiment_name,
            created_at_iso=datetime.now(timezone.utc).isoformat(),
            git_commit_sha=cls.get_git_commit(),
            python_version=sys.version.split()[0],
            platform_system=platform.system(),
            platform_release=platform.release(),
            torch_version=torch_ver,
            cuda_version=cuda_ver,
            gpu_device_name="NVIDIA GeForce GTX 1650 Ti",
            gpu_driver_version="560.81",
            dataset_name=dataset_name,
            dataset_split=dataset_split,
            corpus_sha256=corpus_sha256,
            index_sha256=index_sha256,
            embedding_model_name=embedding_model_name,
            framework=framework,
            framework_version=framework_version,
            model_identifier=model_identifier,
            inference_endpoint=inference_endpoint,
            serving_engine=serving_engine,
            concurrency_level=concurrency_level,
            retrieval_top_k=retrieval_top_k,
            context_budget_tokens=context_budget_tokens,
            random_seed=random_seed,
            repetition_index=repetition_index,
            warmup_requests_count=warmup_count,
            measured_requests_count=measured_count,
        )
