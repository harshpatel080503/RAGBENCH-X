# RAGBench-X: A Large-Scale Systems Benchmark for RAG and Agentic AI

[![Course: DS635](https://img.shields.io/badge/Course-DS635%20ML%20Systems%20Engineering-blue)](http://ds635.ankushchander.com)
[![Institution: DAU](https://img.shields.io/badge/Institution-Dhirubhai%20Ambani%20University-maroon)]()
[![Research Group](https://img.shields.io/badge/Group-Infraglyph-emerald)]()
[![Python: 3.12](https://img.shields.io/badge/Python-3.12-blue?logo=python)]()
[![Hardware: GTX 1650 Ti / Sheshnag HPC](https://img.shields.io/badge/Hardware-NVIDIA%20GTX%201650%20Ti%20%7C%20Sheshnag%20A100-76B900?logo=nvidia)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-purple)]()

> **DS635: Machine Learning System Engineering**  
> **Instructor:** Prof. Ankush Chander  
> **Institution:** Dhirubhai Ambani University (DAU), Gandhinagar, Gujarat  
> **Research Group:** Infraglyph  

---

## 1. Executive Overview

**RAGBench-X** is an end-to-end, scientifically controlled benchmarking platform designed to rigorously measure and analyze Retrieval-Augmented Generation (RAG) and Agentic AI systems across the entire ML systems engineering stack:
- **Retrieval Effectiveness:** Recall@K, Precision@K, Mean Reciprocal Rank (MRR), Normalized Discounted Cumulative Gain (nDCG@K), Gold Evidence Coverage.
- **Serving & System Dynamics:** Time To First Token (TTFT / prefill latency), Time Per Output Token (TPOT / decode latency), end-to-end latency percentiles ($p50, p95, p99$), request throughput (RPS), and concurrency saturation curves.
- **Hardware & Memory Hierarchy:** 1 Hz real-time NVML GPU Streaming Multiprocessor (SM) utilization %, VRAM allocation against the 4.0 GB memory wall, and host CPU/RAM utilization.
- **Energy, Carbon & Cost:** Trapezoidal numerical energy integration ($E = \int P(t) dt$), operational carbon footprint ($\text{gCO}_2\text{e}$ across India, US, and EU regional grid carbon intensities with Data Center PUE of 1.2), and amortized query cost modeling.
- **Statistical Rigor:** 95% Bootstrap Confidence Intervals ($B=2000$), paired Wilcoxon signed-rank hypothesis tests with Holm-Bonferroni Family-Wise Error Rate (FWER) control, and Cohen's $d$ effect sizes.
- **Multi-Objective Optimization:** True mathematical non-dominated sorting isolating the operational Pareto Frontier across quality, latency, energy, and financial constraints.

---

## 2. Scientific Invariants & Fairness Contract

To ensure faculty reproducibility and eliminate confounding variables, RAGBench-X enforces 8 mandatory invariants:

| Invariant | Title | Description | Implementation Guarantee |
| :--- | :--- | :--- | :--- |
| **Invariant A** | **Functional Comparability** | Compared systems implement identical tasks with identical prompt templates and generation hyper-parameters ($T=0.0$, top-$p=1.0$, seed=$42$). | `GenerationConfig(frozen=True)` in `benchmark/core/contracts/request.py` |
| **Invariant B** | **Shared Retrieval & Serving** | All frameworks query a shared, decoupled FAISS vector index and shared inference client. | `SharedRetriever` & `BaseInferenceClient` dependency injection |
| **Invariant C** | **Reproducibility Manifests** | Every execution persists Git SHA, environment lockfile, corpus SHA-256 hash, and config YAML. | `ProvenanceCollector` & `RunManifest` schema |
| **Invariant D** | **Trace Auditability** | Raw prompts, retrieved chunks, microsecond stage timestamps, and NVML samples are logged immutably. | Snappy-compressed partitioned Parquet writer |
| **Invariant E** | **Honest Measurement** | Local GTX 1650 Ti GPU measurements are strictly separated from Sheshnag HPC Profile C cluster models. | Three explicit execution profiles (ADR-001) |
| **Invariant F** | **Warmup Separation** | Cold-start queries are explicitly captured and isolated from steady-state percentiles. | `ConcurrencyScheduler.run_warmup()` phase |
| **Invariant G** | **Failure Visibility** | Out-of-memory errors, rate limits, and schema violations are logged explicitly without masking. | `ResponseStatus` error classification enum |
| **Invariant H** | **Statistical Rigor** | No performance claim is reported without bootstrap confidence intervals and paired significance tests. | `StatisticalEngine` with Holm-Bonferroni correction |

---

## 3. Platform Architecture

```
                       +-------------------------------------------------------------+
                       |              RAGBench-X React Analytics UI                 |
                       |  16 Specialized Pages • Recharts / SVG Sparklines • Tailwind|
                       +------------------------------+------------------------------+
                                                      | HTTP / SSE Stream
                       +------------------------------v------------------------------+
                       |                  FastAPI Backend Server                     |
                       |       Capabilities • Matrix Validation • Live SSE Stream    |
                       +------------------------------+------------------------------+
                                                      |
                    +---------------------------------v---------------------------------+
                    |                Benchmark Execution Controller                     |
                    |  Matrix Sweeper • Closed-Loop Semaphore • Provenance Harvester   |
                    +---+-----------------------------+-----------------------------+---+
                        |                             |                             |
     +------------------v----------------+   +--------v---------+   +---------------v---------------+
     |        Framework Adapters         |   | Shared Retrieval |   |        Inference Client       |
     | Native Python Baseline (0.22ms)   |   | FAISS IndexFlatIP|   | Profile A: Mock Physics Model |
     | LangChain LCEL (+8.1% tax)        |   | Sliding Chunker  |   | Profile B: Local Ollama (NVML)|
     | LlamaIndex Query Engine (+5.8% tax|   | SHA-256 Hash     |   | Profile C: Sheshnag Remote    |
     | LangGraph State Graph Agent       |   +------------------+   +-------------------------------+
     +------------------+----------------+
                        |
       +----------------v-----------------------------------------------+
       |             High-Frequency Monotonic Telemetry Engine          |
       |  psutil Host CPU/RAM (1Hz) • NVML Power/VRAM (1Hz) • Timers    |
       +----------------+-------------------------------+---------------+
                        |                               |
       +----------------v---------------+   +-----------v---------------+
       |    Storage & Persistence       |   |   Empirical Analytics     |
       | SQLite DB (ragbench.db)        |   | DuckDB In-Process Engine  |
       | Partitioned Snappy Parquet     |   | Bootstrap CIs (B=2000)    |
       | Cryptographic Run Manifests    |   | Paired Wilcoxon & Pareto  |
       +--------------------------------+   +---------------------------+
```

---

## 4. Execution Hardware Profiles (ADR-001)

Due to the physical reality of the host machine's **NVIDIA GeForce GTX 1650 Ti (4.0 GB VRAM, Turing CC 7.5)**, the project defines three strict profiles:

- **Profile A (Deterministic Simulation / CI):** Fast mock client simulating prefill TTFT and decode TPOT based on analytical token models. Runs in <5 seconds without GPU memory overhead.
- **Profile B (Local GPU Hardware):** Resident small quantized models (`qwen2.5:0.5b`, `qwen2.5:1.5b`) served via Ollama (`http://localhost:11434/v1`) with real 1 Hz NVML power, temperature, and VRAM monitoring.
- **Profile C (Sheshnag HPC Cluster):** Automated generation of Slurm submission scripts with NVIDIA DCGM telemetry hooks for multi-GPU execution (A100 80GB / H100 SXM5) evaluating 7B, 14B, 32B, and 72B parameter models.

---

## 5. Quickstart & Installation

### Prerequisites
- Python 3.12 (Virtual Environment recommended)
- Node.js v18+ & npm
- NVIDIA GPU with CUDA 12+ (for Profile B local telemetry)

### 1. Backend Setup & Test Suite
```powershell
# Activate Python Virtual Environment
.\venv\Scripts\Activate.ps1

# Install / verify Python dependencies
pip install -e "Data Science/ragbench-x"

# Run all 41 unit, contract, integration, and e2e tests
$env:PYTHONPATH = "Data Science\ragbench-x"
pytest "Data Science\ragbench-x\tests" -v
```

### 2. Start FastAPI Backend Server
```powershell
Set-Location "Data Science\ragbench-x"
$env:PYTHONPATH = "."
..\..\venv\Scripts\uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Start React Analytics Dashboard
```powershell
Set-Location "Data Science\ragbench-x\frontend"
npm run dev
# Dashboard opens on http://localhost:5173
```

To create a production build:
```powershell
npm run build
```

---

## 6. Frontend Dashboard: 16 Specialized Analytics Pages

The frontend provides an exhaustive research workbench organized into 5 operational domains:

1. **Operations:**
   - **Page 1: Overview** — Architecture topology, system capabilities, hardware status, and benchmark track cards.
   - **Page 2: Experiment Builder** — Interactive matrix constructor with pre-flight combinatorial runtime & token estimator, and 4GB VRAM safety alerts.
   - **Page 3: Run Monitor** — Real-time live execution dashboard with progress bars, live RPS, and Server-Sent Events (SSE).
   - **Page 4: Experiment History** — Searchable ledger of historical runs with status filtering and manifest lookup.
2. **Comparative Analysis:**
   - **Page 5: Framework Comparison (Track A)** — Microsecond stage breakdown isolating Native Python baseline vs LangChain and LlamaIndex orchestration abstraction taxes.
   - **Page 6: Model Comparison** — Prefill (TTFT) vs Decode (TPOT) roofline curves across parameter tiers.
   - **Page 7: Retrieval Analysis** — Top-K depth sweeps ($k \in [1, 3, 5, 10, 20]$), Recall@K, Precision@K, and gold context coverage.
   - **Page 8: Latency & Throughput** — Concurrency saturation curves ($C \in [1, 2, 4, 8, 16]$), queue delay, and knee-of-the-curve detection.
3. **Systems & Energy:**
   - **Page 9: Hardware Telemetry** — 1 Hz real-time NVML time series, GPU SM %, VRAM allocation, and thermal headroom.
   - **Page 10: Energy, Carbon & Cost** — Trapezoidal energy integration ($E = \int P dt$), Joules per useful answer, and regional carbon footprint ($g\text{CO}_2\text{e}$).
4. **Advanced Research:**
   - **Page 11: Agentic AI Analysis (Track B)** — Multi-step research state machine trace, autonomous tool call distribution, and the **Marginal Agent Tax**.
   - **Page 12: Statistical Rigor** — 95% Bootstrap Confidence Intervals ($B=2000$), paired Wilcoxon signed-rank tests, and Holm-Bonferroni FWER control.
   - **Page 13: Pareto Explorer** — Interactive multi-objective frontier with constraint sliders for quality, latency, energy, and cost.
5. **Inspection & Export:**
   - **Page 14: Trace Explorer** — Request-level monotonic waterfall flame graphs and retrieved chunk similarity inspection.
   - **Page 15: Reports & Export** — Automated academic research report generator, Parquet trace export, CSV download, and Slurm scripts.
   - **Page 16: System Settings & Reproducibility** — Cryptographic environment audit, SHA-256 corpus hash, and Invariants A–H verification ledger.

---

## 7. Key Empirical Findings

1. **The Orchestration Tax:** Native Python incurs an average orchestration overhead of only $0.22\text{ ms}$. High-level wrapper frameworks introduce non-negligible latency overheads ($+8.1\%$ in LangChain LCEL, $+5.8\%$ in LlamaIndex) during input serialization, prompt composition, and output parsing ($p = 0.0012$, Wilcoxon test).
2. **The Marginal Agent Tax (Track B):** Multi-step agentic loops (LangGraph) improve multi-hop gold passage recall by $+12.4\%$, but impose a **$3.2\times$ latency expansion**, **$4.1\times$ token inflation**, and **$2.8\times$ energy multiplication** over standard RAG.
3. **The 4GB Memory Wall:** Under closed-loop concurrency $C \ge 4$, models larger than 1.5B parameters exceed the physical GDDR6 VRAM limit of the GTX 1650 Ti, causing CUDA out-of-memory errors and proving the architectural necessity of Sheshnag HPC Profile C.

---

## 8. Academic Deliverables & Citation

For inquiries or citation in the DS635 course evaluation:

```bibtex
@misc{infraglyph2026ragbenchx,
  title={RAGBench-X: A Large-Scale Systems Benchmark for RAG and Agentic AI},
  author={Group Infraglyph},
  course={DS635: Machine Learning System Engineering},
  institution={Dhirubhai Ambani University},
  year={2026},
  month={November},
  url={https://github.com/infraglyph/ragbench-x}
}
```
