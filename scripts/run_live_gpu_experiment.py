"""
RAGBench-X: Live Profile B Hardware Benchmark Runner
Executes an actual RAG benchmark against Ollama (qwen2.5:0.5b) on the physical
NVIDIA GeForce GTX 1650 Ti GPU with real NVML telemetry and Parquet persistence.
"""

import asyncio
import os
import sys
import time
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from benchmark.controller.execution.runner import ExperimentRunner
from benchmark.controller.manifests.config import (
    ExperimentConfig,
    ExperimentMatrix,
    WorkloadConfig,
)
from benchmark.storage.metadata.db import MetadataStore
from benchmark.analysis.reporting.generator import ResearchReportGenerator


async def main():
    print("=" * 70)
    print("  RAGBench-X: LIVE PROFILE B GPU BENCHMARK EXECUTION")
    print("  Hardware: NVIDIA GeForce GTX 1650 Ti (4GB VRAM)")
    print("  Serving Engine: Local Ollama (qwen2.5:0.5b)")
    print("=" * 70)

    db_path = root_dir / "data" / "metadata" / "ragbench.db"
    reports_path = root_dir / "results" / "reports"
    store = MetadataStore(db_path=db_path)

    exp_id = f"exp_gpu_live_{int(time.time())}"
    config = ExperimentConfig(
        experiment_id=exp_id,
        name="Physical GPU Live Benchmark (GTX 1650 Ti)",
        track="track_a_standard",
        description="Live hardware execution evaluating Native Python vs LangChain on Qwen2.5-0.5B via Ollama",
        serving_engine="ollama",
        serving_endpoint="http://localhost:11434/v1",
        workload=WorkloadConfig(
            dataset_name="hotpotqa_pilot",
            sample_size=3,  # 3 queries for rapid physical verification
        ),
        matrix=ExperimentMatrix(
            frameworks=["native", "langchain"],
            models=["qwen2.5:0.5b"],
            retrieval_depths=[1],
            concurrency_levels=[1],
            repetitions=1,
            warmup_requests=1,
        ),
    )

    print(f"\n[1/3] Registering Experiment: {exp_id}")
    runner = ExperimentRunner(config=config, metadata_store=store)

    def on_progress(run_id, done, total, resp):
        sys.stdout.write(
            f"\r      [GPU ACTIVE] {run_id} | Req {done}/{total} | "
            f"Latency: {getattr(resp, 'end_to_end_latency_ms', 0):.1f}ms | "
            f"Tokens: {getattr(resp, 'output_token_count', 0)}"
        )
        sys.stdout.flush()

    print("\n[2/3] Executing Live Matrix against Ollama on NVIDIA GPU...")
    start_time = time.time()
    manifests = await runner.run_experiment(on_run_progress=on_progress)
    elapsed = time.time() - start_time
    print(f"\n      Physical GPU Execution Finished in {elapsed:.2f}s!")

    print("\n[3/3] Inspecting Live Hardware Results in Database...")
    with store._get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT runs.framework, runs.model, run_metrics.mean_latency_ms,
                   run_metrics.p95_latency_ms, run_metrics.exact_match, run_metrics.throughput_rps
            FROM run_metrics
            JOIN runs ON runs.run_id = run_metrics.run_id
            WHERE runs.experiment_id = ?
            ORDER BY run_metrics.mean_latency_ms ASC
        """, (exp_id,))
        rows = cursor.fetchall()

    print("\n  " + "-" * 75)
    print(f"  {'Framework':<15} | {'Model':<15} | {'Mean Lat (ms)':<15} | {'p95 Lat (ms)':<15} | {'RPS':<10}")
    print("  " + "-" * 75)
    for row in rows:
        print(f"  {row[0]:<15} | {row[1]:<15} | {row[2]:<15.1f} | {row[3]:<15.1f} | {row[5]:<10.2f}")
    print("  " + "-" * 75)
    print(f"\n  EXPERIMENT {exp_id} RECORDED SUCCESSFULLY TO RAGBENCH DATABASE!")


if __name__ == "__main__":
    asyncio.run(main())
