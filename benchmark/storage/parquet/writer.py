"""
RAGBench-X: Partitioned Parquet Storage Writer
Serializes request traces, host samples, and GPU samples into Snappy-compressed Parquet (Prompt §18.2).
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import List, Optional
import pandas as pd

from benchmark.core.contracts.response import BenchmarkResponse
from benchmark.core.contracts.telemetry import GPUSample, HostSample, SpanRecord


class ParquetWriter:
    """Persists experimental records into partitioned Parquet directories."""

    def __init__(self, base_dir: str | Path = "results/runs"):
        self.base_dir = Path(base_dir)

    def write_run_records(
        self,
        run_id: str,
        responses: List[BenchmarkResponse],
        spans: Optional[List[SpanRecord]] = None,
        host_samples: Optional[List[HostSample]] = None,
        gpu_samples: Optional[List[GPUSample]] = None,
    ) -> Path:
        """Writes all tables for a run to results/runs/<run_id>/."""
        run_dir = self.base_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

        # 1. Responses Table
        if responses:
            resp_dicts = []
            for r in responses:
                d = r.model_dump()
                # Flatten stage timings
                stage_timings = d.pop("stage_timings", {})
                for k, v in stage_timings.items():
                    d[f"timing_{k}"] = v

                d["citations_count"] = len(d.get("citations", []))
                d.pop("citations", None)

                # Serialize lists/dicts to strings to prevent empty struct PyArrow errors
                d["retrieved_chunk_ids"] = ",".join(d.get("retrieved_chunk_ids", []))
                d["cited_chunk_ids"] = ",".join(d.get("cited_chunk_ids", []))
                d["retrieval_scores"] = json.dumps(d.get("retrieval_scores", []))
                d["artifact_references"] = json.dumps(d.get("artifact_references", {}))

                resp_dicts.append(d)

            df_resp = pd.DataFrame(resp_dicts)
            df_resp.to_parquet(run_dir / "responses.parquet", compression="snappy", index=False)

        # 2. Stage Spans Table
        if spans:
            span_dicts = []
            for s in spans:
                sd = s.model_dump()
                sd["attributes"] = json.dumps(sd.get("attributes", {}))
                span_dicts.append(sd)

            df_spans = pd.DataFrame(span_dicts)
            df_spans.to_parquet(run_dir / "stage_spans.parquet", compression="snappy", index=False)

        # 3. Host Telemetry Table
        if host_samples:
            df_host = pd.DataFrame([h.model_dump() for h in host_samples])
            df_host.to_parquet(run_dir / "host_samples.parquet", compression="snappy", index=False)

        # 4. GPU Telemetry Table
        if gpu_samples:
            df_gpu = pd.DataFrame([g.model_dump() for g in gpu_samples])
            df_gpu.to_parquet(run_dir / "gpu_samples.parquet", compression="snappy", index=False)

        return run_dir
