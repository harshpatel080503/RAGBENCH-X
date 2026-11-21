# RAGBench-X: Architectural Decision Records (ADRs)

**Course:** DS635 — Machine Learning System Engineering  
**Project:** RAGBench-X — Large-Scale Systems Benchmark for RAG and Agentic AI  

---

## ADR-001: Three-Tier Execution Profiles (Local vs. GPU vs. Sheshnag HPC)
* **Status:** ACCEPTED  
* **Context:** The local development machine possesses an NVIDIA GeForce GTX 1650 Ti GPU with 4.0 GB VRAM. Serving large models (7B, 14B, 20B+) locally at FP16 is physically impossible within 4GB VRAM without aggressive quantization or offloading, which affects inference timing. Furthermore, remote access to the Sheshnag GPU cluster may have network, credential, or scheduling latencies.
* **Decision:** Implement three clearly segregated, explicit execution profiles:
  - **Profile A (Local Dev & Mock):** Employs fast deterministic synthetic fixtures and CPU/mock inference to test contracts, storage, APIs, and the UI without requiring GPU allocation.
  - **Profile B (Local GPU Pilot):** Serves Small Tier models (0.5B to 1.5B parameters, e.g., `qwen2.5:0.5b`, `qwen2.5:1.5b`) fully resident in the 4GB VRAM of the GTX 1650 Ti, capturing real NVML power and latency telemetry.
  - **Profile C (Sheshnag HPC / Slurm):** Provides automated Slurm job generation scripts (`sbatch`) for execution on datacenter GPUs (A100/H100), generating complete reproducibility manifests and syncing Parquet artifacts.
* **Consequences:** Eliminates any temptation to fabricate results or simulate large models as if they were executed locally on the 4GB GPU. Preserves scientific honesty.

---

## ADR-002: Modular Monolith vs. Microservice Mesh
* **Status:** ACCEPTED  
* **Context:** The proposal requires comparing framework orchestration overhead with microsecond precision. If adapters and shared services are deployed as separate microservices communicating over network HTTP/gRPC, network jitter and serialization will swamp subtle framework overhead differences ($\sim 2\text{--}15\text{ms}$).
* **Decision:** Implement RAGBench-X as a **modular monolith**. Framework adapters, shared retrievers, and telemetry collectors run within the same Python process boundary, utilizing high-performance in-memory call contracts. The LLM serving layer (Ollama/vLLM) runs as a dedicated local server process.
* **Consequences:** Microsecond-accurate span measurement without external network noise. Eliminates operational overhead of container orchestrators during local research.

---

## ADR-003: Hybrid Storage Engine (SQLite + Parquet + DuckDB)
* **Status:** ACCEPTED  
* **Context:** Benchmarks generate two fundamentally different data patterns: (1) transactional state transitions (runs created, queued, completed) requiring ACID properties; (2) high-frequency time-series telemetry (1Hz GPU samples, per-request stage traces) generating millions of rows that require fast analytical aggregations.
* **Decision:**
  - **SQLite:** Used for relational metadata, experiment definitions, and run status.
  - **Partitioned Parquet:** Used for immutable per-request traces and hardware samples, stored under `results/runs/<run_id>/`.
  - **DuckDB:** Embedded in-process OLAP engine that queries Parquet partitions directly using columnar vectorization, computing percentiles ($p50, p95, p99$) and Pareto sets in single-digit milliseconds.
* **Consequences:** Zero external database servers required. Highly portable, reproducible, and Git/archive-friendly.

---

## ADR-004: Standard RAG (Track A) vs. Agentic RAG (Track B) Separation
* **Status:** ACCEPTED  
* **Context:** Some literature attempts to directly rank standard single-turn RAG against complex multi-step agentic systems on a single leaderboard. This is scientifically invalid because agentic systems perform autonomous query rewriting, multiple retrieval loops, and self-reflection, consuming fundamentally different numbers of tokens and LLM calls.
* **Decision:** Enforce strict separation into **Track A (Standard RAG)** and **Track B (Agentic RAG)**. Track A compares Native vs. LangChain vs. LlamaIndex vs. LangGraph on single-turn grounded QA under identical prompt and retrieval constraints. Track B evaluates multi-step agentic architectures (LangGraph, CrewAI, AutoGen) on complex multi-document research tasks, measuring the "marginal agent tax" (additional tokens, latency, Joules, and tool calls per successful task).
* **Consequences:** Guarantees functional comparability (Invariant A) and enables fair evaluation of framework abstractions.

---

## ADR-005: Power and Energy Telemetry Methodology
* **Status:** ACCEPTED  
* **Context:** Hardware energy accumulators are exposed natively in Linux NVIDIA DCGM on datacenter accelerators (A100, H100), but consumer/mobile Turing GPUs on Windows expose instantaneous power draw (Watts) via NVML / `nvidia-smi`.
* **Decision:**
  - Sample instantaneous power $P_i$ (Watts) at 1 Hz intervals during active benchmark execution windows using NVML.
  - Compute total energy consumed $E$ (Joules) using numerical trapezoidal integration:
    $$E = \sum_{i=1}^{N} \frac{P_i + P_{i-1}}{2} \cdot (t_i - t_{i-1})$$
  - Concurrently record baseline idle power ($P_{\text{idle}}$) before run commencement and report both Gross Energy and Baseline-Adjusted Net Energy.
  - Label all power and energy values explicitly as `MEASURED_NVML`, `MEASURED_DCGM`, or `ESTIMATED_PROXY`.
* **Consequences:** Mathematically sound, scientifically transparent energy quantification on both Windows development laptops and Linux HPC clusters.

---

## ADR-006: True Multi-Objective Pareto Optimization Formulation
* **Status:** ACCEPTED  
* **Context:** Many benchmarks compute an arbitrary weighted sum of accuracy and latency (e.g., $0.6 \times \text{Accuracy} + 0.4 / \text{Latency}$) and label the top score "optimal." This collapses trade-offs and arbitrarily favors specific user preferences.
* **Decision:** Implement true non-dominated Pareto frontier calculation across four primary objectives:
  1. **Maximize:** Answer Quality (Token F1 / Exact Match)
  2. **Maximize:** System Throughput (Req/sec or Goodput under SLO)
  3. **Minimize:** Tail Latency ($p95$ in milliseconds)
  4. **Minimize:** Energy per Useful Answer (Joules)
  A configuration $A$ dominates $B$ if and only if:
  $$\forall i \in \text{Objectives}, \quad f_i(A) \ge f_i(B) \quad \text{and} \quad \exists j \in \text{Objectives}, \quad f_j(A) > f_j(B)$$
* **Consequences:** Provides researchers and engineers with an evidence-based trade-off map rather than a misleading single-winner ranking.
