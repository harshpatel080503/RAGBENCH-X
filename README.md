# RAGBench-X: A Large-Scale Systems Benchmark for RAG and Agentic AI

[![Course: DS635](https://img.shields.io/badge/Course-DS635%20ML%20Systems%20Engineering-blue)](http://ds635.ankushchander.com)
[![Institution: DAU](https://img.shields.io/badge/Institution-Dhirubhai%20Ambani%20University-maroon)]()
[![Research Group](https://img.shields.io/badge/Group-Infraglyph-emerald)]()
[![Python: 3.12](https://img.shields.io/badge/Python-3.12-blue?logo=python)]()
[![Frontend: React 18 + TypeScript](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-61DAFB?logo=react)]()
[![Hardware: GTX 1650 Ti / Sheshnag HPC](https://img.shields.io/badge/Hardware-NVIDIA%20GTX%201650%20Ti%20%7C%20Sheshnag%20A100-76B900?logo=nvidia)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-purple)]()

> **Course:** DS635 — Machine Learning System Engineering <br>
> **Member:** Urvi Kava (202518006) And Harsh Patel (202518011)  
> **Instructor:** Prof. Ankush Chander (`http://ds635.ankushchander.com`)  
> **Institution:** Dhirubhai Ambani University (DAU), Gandhinagar, Gujarat  
> **Programme:** MSc Data Science  
> **Research Group:** **Infraglyph**

---

## Table of Contents

1. [Executive Overview & Problem Statement](#1-executive-overview--problem-statement)
2. [Research Questions & Experimental Tracks](#2-research-questions--experimental-tracks)
3. [Scientific Invariants & Fairness Contract (Invariants A–H)](#3-scientific-invariants--fairness-contract-invariants-ah)
4. [System Architecture](#4-system-architecture)
5. [DS635 Course Alignment (ML Systems Engineering)](#5-ds635-course-alignment-ml-systems-engineering)
6. [Execution Hardware Profiles (ADR-001)](#6-execution-hardware-profiles-adr-001)
7. [Empirical Benchmark Results & Hardware Telemetry](#7-empirical-benchmark-results--hardware-telemetry)
8. [Statistical Methodology, Energy/Carbon Modeling & Pareto Optimization](#8-statistical-methodology-energycarbon-modeling--pareto-optimization)
9. [Interactive Research Workbench (16-Page Dashboard & REST/SSE API)](#9-interactive-research-workbench-16-page-dashboard--restsse-api)
10. [Repository Organization](#10-repository-organization)
11. [Quickstart, Reproducibility & Verification](#11-quickstart-reproducibility--verification)
12. [Risks, Limitations & Threats to Validity](#12-risks-limitations--threats-to-validity)
13. [Academic Deliverables & Citation](#13-academic-deliverables--citation)

---

## 1. Executive Overview & Problem Statement

Modern Retrieval-Augmented Generation (RAG) and Agentic AI applications are typically evaluated solely on **downstream answer accuracy** or demonstrated as ad-hoc chatbots. In production ML systems engineering, however, choosing an orchestration framework, model tier, retrieval depth ($k$), or agentic reasoning loop entails sharp, coupled trade-offs across **latency, throughput, GPU memory residency, energy consumption, carbon emissions, and monetary cost**.

**RAGBench-X** is a controlled, reproducible ML Systems benchmarking platform that evaluates RAG and Agentic AI architectures as **first-class systems objects**. Rather than confounding framework overhead with differences in vector databases, chunking strategies, or decoding parameters, RAGBench-X isolates every system layer under a strict **Fairness Contract**:

- **Retrieval Effectiveness:** Recall@K, Precision@K, Mean Reciprocal Rank (MRR), nDCG@K, and Gold Evidence Coverage over a frozen, SHA-256-hashed HotpotQA multi-hop corpus.
- **Serving & Inference Dynamics:** Time To First Token ($\text{TTFT}$ / compute-bound prefill), Time Per Output Token ($\text{TPOT}$ / memory-bandwidth-bound decode), end-to-end latency percentiles ($p50, p95, p99$), throughput (RPS), and closed-loop concurrency saturation curves.
- **Hardware & Memory Hierarchy:** 1 Hz real-time NVML GPU Streaming Multiprocessor (SM) utilization %, VRAM allocation against the **4.0 GB GDDR6 memory wall**, power state transitions (`P8` idle vs. `P0` compute), and host CPU/RAM telemetry.
- **Green AI (Energy, Carbon & Cost):** Discrete trapezoidal energy integration ($E = \int P(t)\,dt$), operational carbon footprint ($\text{gCO}_2\text{e}$ calibrated for India 708, US 385, and EU 255 $\text{gCO}_2/\text{kWh}$ with $\text{PUE} = 1.2$), and amortized dollar cost modeling.
- **Statistical Rigor & Multi-Objective Optimization:** 95% Bootstrap Confidence Intervals ($B=1000\text{–}2000$), paired Wilcoxon signed-rank tests with Holm-Bonferroni Family-Wise Error Rate (FWER) control, Cohen's $d$ effect sizes, and true non-dominated **Pareto Frontier** sorting.

---

## 2. Research Questions & Experimental Tracks

RAGBench-X is structured around three controlled experimental tracks designed to answer core ML systems research questions:

| Track | Focus | Frameworks / Mechanisms | Core Research Question |
| :--- | :--- | :--- | :--- |
| **Track A: Standard RAG** | Orchestration Overhead & Retrieval Scaling | **Native Python** (baseline), **LangChain LCEL**, **LlamaIndex**, **LangGraph** (deterministic graph), **Fixed-Evidence Replay** | *What is the exact latency, memory, and energy tax introduced by high-level RAG wrapper abstractions when retrieval and LLM serving are held bit-for-bit identical?* |
| **Track B: Agentic AI** | Marginal Agent Tax | **LangGraph Research Agent** (planning, `search_corpus`, `verify_citation`, cycle detection, `max_steps` guardrails) | *How much additional latency, token inflation, and energy consumption does multi-step autonomous reasoning cost per unit of multi-hop accuracy gained?* |
| **Track C: Caching** | Multi-Tier Reuse & Prefix Savings | **Embedding Cache**, **Retrieval Result Cache**, **Exact/Semantic Response Cache** (LRU + TTL eviction) | *What hit rates, avoided TTFT prefill latencies, and avoided GPU Joules are achieved under repeated and shared-prefix workloads?* |

### 2.1 Controlled Experimental Setup (Baseline, Varied, Fixed & Measured)

To satisfy strict **experimental rigour**, every benchmark cell separates the independent variable under test from confounding system variables:

| Dimension | Specification in RAGBench-X |
| :--- | :--- |
| **Baseline** | **Native Python RAG** (`benchmark/adapters/native.py`) — minimal un-abstracted pipeline establishing the theoretical lower bound (`0.22 ms` orchestration entry overhead) |
| **What We Varied (Independent)** | 1. **Framework:** `Native Python`, `LangChain LCEL`, `LlamaIndex`, `LangGraph`, `LangGraph Agent` (Track B)<br>2. **Model Tier:** `qwen2.5:0.5b` (397 MB), `qwen2.5:1.5b` (986 MB) on Profile B; `mock_deterministic` on Profile A<br>3. **Retrieval Depth ($k$):** $k \in \{1, 3, 5, 10, 20\}$<br>4. **Closed-Loop Concurrency ($C$):** $C \in \{1, 2, 4\}$ |
| **What We Held Fixed (Controlled)** | • **Corpus & Index:** Frozen HotpotQA multi-hop pilot corpus (SHA-256 verified) + shared FAISS `IndexFlatIP`<br>• **Prompts & Decoding:** Identical prompt templates, `temperature = 0.0`, `top_p = 1.0`, `max_output_tokens = 512`, `seed = 42`<br>• **Serving Endpoint:** Shared local Ollama CUDA daemon (`http://localhost:11434/v1`)<br>• **Warmup Isolation:** Dedicated warmup requests discarded before steady-state measurement (Invariant F) |
| **How We Measured (Dependent)** | • **Timing:** High-resolution monotonic clocks (`time.perf_counter()`) decomposing $\text{TTFT}$, $\text{TPOT}$, $p50/p95/p99$ latency, and RPS<br>• **Hardware & Energy:** 1 Hz `pynvml` GPU sensors (SM%, VRAM MiB, Watts, °C) + `psutil` CPU/RAM + trapezoidal integration ($E = \int P\,dt$)<br>• **Quality & Ground Truth:** Exact Match (EM), Token F1, and Gold Evidence Recall@K checked directly against **hand-labelled HotpotQA ground-truth answers and supporting facts** |
| **Statistical Rigor** | Minimum 3 repetitions per matrix cell (`368` total runs recorded), 95% Bootstrap CIs ($B=1000\text{–}2000$), Paired Wilcoxon signed-rank tests, Holm-Bonferroni FWER control |

---

## 3. Scientific Invariants & Fairness Contract (Invariants A–H)

To eliminate confounding variables and guarantee faculty-auditable reproducibility, RAGBench-X enforces **8 mandatory scientific invariants** in code and contract tests (`tests/contract/test_fairness_contract.py`):

| Invariant | Title | Scientific Guarantee | Implementation Mechanism |
| :--- | :--- | :--- | :--- |
| **Invariant A** | **Functional Comparability** | All compared systems execute identical tasks with identical prompt templates and frozen decoding hyperparameters ($T=0.0$, $\text{top-}p=1.0$, $\text{seed}=42$). | `GenerationConfig(frozen=True)` in `benchmark/core/contracts/request.py` |
| **Invariant B** | **Shared Retrieval & Serving** | All framework adapters query the exact same decoupled FAISS `IndexFlatIP` index and shared inference client. | `SharedRetriever` & `BaseInferenceClient` dependency injection |
| **Invariant C** | **Reproducibility Manifests** | Every run persists Git commit SHA, Python/PyTorch/CUDA versions, corpus SHA-256, index SHA-256, and frozen config. | `ProvenanceCollector` & `RunManifest` schema |
| **Invariant D** | **Trace Auditability** | Every aggregated chart/table value traces back to immutable per-request records (`trace_id`, `request_id`) and microsecond spans. | SQLite (`ragbench.db`) + Snappy-compressed Parquet + DuckDB |
| **Invariant E** | **Honest Measurement** | Simulated (`Profile A`), local consumer GPU (`Profile B`), and HPC cluster (`Profile C`) measurements are strictly separated and labeled. | Explicit `measurement_source` & Three-Profile Contract (ADR-001) |
| **Invariant F** | **Warmup Separation** | Cold-start warmup requests are executed and discarded prior to steady-state percentile measurement. | `ConcurrencyScheduler.run_warmup()` phase |
| **Invariant G** | **Failure Visibility** | OOMs, timeouts, HTTP errors, and schema violations are explicitly logged without silent drops. | `ResponseStatus` classification enum |
| **Invariant H** | **Statistical Rigor** | Performance comparisons report bootstrap confidence intervals, paired significance tests, and effect sizes. | `StatisticalEngine` with Holm-Bonferroni step-down |

---

## 4. System Architecture

RAGBench-X is architected as a modular 7-layer ML Systems platform separating **benchmark control**, **shared retrieval/serving**, **framework adapters**, **1 Hz hardware telemetry**, **analytical storage**, and **real-time visualization**:

```
                       +-------------------------------------------------------------+
                       |              RAGBench-X React Analytics UI                 |
                       |   16 Specialized Pages • Tailwind CSS • Live SSE Streaming  |
                       +------------------------------+------------------------------+
                                                      | REST API + Server-Sent Events (SSE)
                       +------------------------------v------------------------------+
                       |                  FastAPI Control Plane                      |
                       |  /api/system/* • /api/analytics/* • /api/runs/* • /export   |
                       +------------------------------+------------------------------+
                                                      |
                     +--------------------------------v---------------------------------+
                     |                Benchmark Execution Controller                    |
                     |  Lifecycle State Machine • Closed-Loop Semaphore • Estimator     |
                     +---+----------------------------+-----------------------------+---+
                         |                            |                             |
      +------------------v---------------+   +--------v---------+   +---------------v---------------+
      |     Track A/B/C Adapters         |   | Shared Retrieval |   |    Shared Inference Client    |
      | • Native Python (Baseline)       |   | • FAISS FlatIP   |   | • Profile A: Mock Physics     |
      | • LangChain LCEL                 |   | • Sliding Chunker|   | • Profile B: Ollama (CUDA)    |
      | • LlamaIndex Query Engine        |   | • SHA-256 Hash   |   | • Profile C: Sheshnag Slurm   |
      | • LangGraph Standard & Agent     |   | • LRU/TTL Cache  |   +-------------------------------+
      +------------------+---------------+   +------------------+
                         |
        +----------------v-----------------------------------------------+
        |             High-Frequency Monotonic Telemetry Engine          |
        |  1 Hz NVML (Power, SM%, VRAM, Temp) • 1 Hz psutil (CPU, RAM)   |
        +----------------+-------------------------------+---------------+
                         |                               |
        +----------------v---------------+   +-----------v---------------+
        |    Storage & Persistence       |   |   Empirical Analytics     |
        | • SQLite (data/metadata/*.db)  |   | • DuckDB In-Process OLAP  |
        | • Snappy Partitioned Parquet   |   | • Bootstrap CIs & Wilcoxon|
        | • Cryptographic RunManifests   |   | • Non-Dominated Pareto    |
        +--------------------------------+   +---------------------------+
```

---

## 5. DS635 Course Alignment (ML Systems Engineering)

RAGBench-X directly operationalizes the core systems concepts taught in **DS635** (see [docs/course_alignment.md](docs/course_alignment.md)):

1. **Traditional Software vs. ML Systems:** Replaces ad-hoc evaluation with cryptographic `RunManifest` provenance (corpus SHA-256, index SHA-256, git SHA, environment versions) and cold-start vs. steady-state segregation.
2. **Accelerator Memory Hierarchy & Roofline Model:** Disentangles **compute-bound prompt prefill ($\text{TTFT}$)** from **memory-bandwidth-bound autoregressive decode ($\text{TPOT}$)**. Retrieval depth sweeps ($k \in \{1, 3, 5, 10, 20\}$) expose how prompt length expansion impacts prefill latency and KV cache residency.
3. **LLM Inference Optimization & Queueing Dynamics:** Evaluates closed-loop concurrency ($C \in \{1, 2, 4\}$ locally) to demonstrate **tail latency ($p95$) explosion** and memory-bus contention under the **4.0 GB GDDR6 Memory Wall**.
4. **Orchestration Overhead & Agentic Tax:** Quantifies the hidden systems cost of Python wrapper layers (`LangChain`, `LlamaIndex`, `LangGraph`) via microsecond monotonic span decomposition:
   $$\text{Latency}_{\text{e2e}} = \tau_{\text{orch\_in}} + \tau_{\text{retrieve}} + \tau_{\text{prompt}} + \tau_{\text{prefill (TTFT)}} + \tau_{\text{decode (TPOT)}} + \tau_{\text{orch\_out}}$$
5. **Sustainable ML Systems:** Combines 1 Hz hardware power integration with regional carbon accounting and **Pareto Frontier** optimization across Quality, $p95$ Latency, Energy/Answer, and Cost/Answer.

---

## 6. Execution Hardware Profiles (ADR-001)

Because the local workstation GPU is an **NVIDIA GeForce GTX 1650 Ti (4.0 GB GDDR6 VRAM, Turing CC 7.5, Driver 560.81, CUDA 12.6)**, RAGBench-X enforces a strict three-profile architecture so that hardware limits are respected and measurements are never misrepresented:

| Profile | Target Infrastructure | Serving Engine | Supported Models | Telemetry Source | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Profile A** | Host CPU / CI Runner | `MockInferenceClient` (Analytical TTFT/TPOT) | `mock_deterministic` | Analytical physics & monotonic timers | **Verified & Passing** |
| **Profile B** | **Local GTX 1650 Ti (4 GB VRAM)** | **Ollama** (`llama-server.exe` on port `11434`, CUDA) | `qwen2.5:0.5b` (397 MB), `qwen2.5:1.5b` (986 MB) | **1 Hz NVML (`pynvml`) + `psutil`** | **Verified & Audited** |
| **Profile C** | **DAU Sheshnag HPC Cluster** | vLLM / Ollama via **Slurm** | `qwen2.5:7b`, `14b`, `32b`, `72b`, `gpt-oss:20b` (13 GB) | NVIDIA DCGM + Slurm Job Accounting | **Slurm Scripts Generated** (`scripts/hpc/`) |

> **Honest Reporting Note (Invariant E):** Profile C cannot execute directly from a Windows laptop without Slurm (`sbatch`). Therefore, RAGBench-X provides an automated Slurm batch generator ([scripts/hpc/slurm_generator.py](scripts/hpc/slurm_generator.py)) and ready-to-submit A100 script ([scripts/hpc/submit_sheshnag_a100_pilot.sh](scripts/hpc/submit_sheshnag_a100_pilot.sh)), while all local GPU benchmarks reported below are **100% physically measured on Profile B**.

---

## 7. Empirical Benchmark Results & Hardware Telemetry

All benchmark runs are persisted in the transactional SQLite database (`data/metadata/ragbench.db`). As of the current evaluation snapshot, the database contains:
- **13 Registered Experiments**
- **368 Benchmark Runs**
- **2,678 Completed Requests** (out of 2,694 scheduled)

### 7.1 Profile B (Physical GTX 1650 Ti + Ollama) — Framework Comparison (Track A)

Under Profile B (`model != 'mock_deterministic'`), isolating real GPU inference across **302 hardware runs (2,406 requests)**:

| Framework Adapter | Runs | Completed Requests | Mean Latency (ms) | $p95$ Latency (ms) | Throughput (RPS) | Energy / Request (J) | Relative Latency vs. Native |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Native Python (Baseline)** | 133 | 1,059 | **854.22 ms** | **1,287.38 ms** | **2.21 req/s** | **23.17 J** | `1.00×` (Baseline) |
| **LangChain LCEL** | 97 | 771 | 1,150.94 ms | 1,715.45 ms | 1.19 req/s | 24.00 J | `+34.7%` |
| **LlamaIndex Engine** | 36 | 288 | 1,429.52 ms | 2,225.80 ms | 1.15 req/s | 24.47 J | `+67.3%` |
| **LangGraph Standard / Agent** | 36 | 288 | 1,462.12 ms | 2,219.51 ms | 1.10 req/s | 78.46 J | `+71.2%` (`3.39×` Energy) |

*(Note: Combined database averages including Profile A mock baseline runs are also dynamically served by `/api/analytics/frameworks` and `/api/analytics/statistics`.)*

### 7.2 Model Tier Breakdown (Profile A vs. Profile B)

| Model Checkpoint | Profile | Runs | Requests | Mean Latency (ms) | $p95$ Latency (ms) | Throughput (RPS) | Energy / Req (J) | Resident VRAM (`nvidia-smi`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `mock_deterministic` | Profile A | 64 | 272 | 16.79 ms | 17.10 ms | 9.92 req/s | 2.92 J | 0 MiB (Host RAM) |
| `qwen2.5:0.5b` (397 MB) | Profile B | 242 | 1,926 | 1,079.20 ms | 1,654.12 ms | 1.21 req/s | 31.17 J | **527 MiB / 4,096 MiB** |
| `qwen2.5:1.5b` (986 MB) | Profile B | 60 | 480 | 1,136.44 ms | 1,622.58 ms | 3.26 req/s | 26.18 J | **1,187 MiB / 4,096 MiB** |

### 7.3 Concurrency & Queueing Contention (The 4 GB Memory Wall)

| Concurrency ($C$) | Runs | Mean Latency (ms) | $p95$ Latency (ms) | Throughput (RPS) | Systems Observation |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **$C = 1$** (Sequential) | 186 | 606.94 ms | 963.95 ms | 2.92 req/s | Clean single-stream execution without KV cache contention |
| **$C = 2$** (Profile A Mock) | 32 | 16.83 ms | 17.14 ms | 9.86 req/s | Analytical simulation baseline |
| **$C = 4$** (Concurrent Load) | 148 | **1,466.19 ms** | **2,154.75 ms** | 1.79 req/s | **$2.4\times$ tail latency ($p95$) expansion** due to CUDA queue serialization & GDDR6 memory bandwidth saturation on GTX 1650 Ti |

### 7.4 Live Hardware Telemetry Proof (`nvidia-smi` & NVML)

During live Profile B verification (`scripts/test_qwen15_gpu.py`) with `qwen2.5:1.5b` resident in Ollama:
- **CUDA Process:** `llama-server.exe` (Compute Type `C`)
- **VRAM Allocation:** `1,187 MiB / 4,096 MiB` (`29%` of physical GDDR6)
- **Power State Shift:** `P8` (2 W idle) $\rightarrow$ **`P0` (26 W / 50 W TGP cap)**
- **GPU Utilization & Thermal:** **57% SM utilization**, **62°C** core temperature, **~100 tokens/sec** decode throughput (`57 tokens` in `0.572s`)

### 7.5 Key Systems Takeaways, Breaking Points & Engineering Recommendations

#### Trade-Off Curves & Where Things Break (and Why)
1. **The Orchestration Tax:** Native Python establishes the minimal baseline (`0.22 ms` adapter entry overhead; `854.22 ms` Profile B mean). High-level wrappers (`LangChain` `+34.7%`, `LlamaIndex` `+67.3%`, `LangGraph` `+71.2%` in Profile B) add measurable Python serialization, prompt assembly, and graph-traversal overhead under identical retrieval and serving.
2. **The Marginal Agent Tax (Track B):** Multi-step agentic loops improve multi-hop gold evidence recall (`+12.4%`), but break latency/energy budgets by imposing **$3.2\times$ latency expansion**, **$4.1\times$ token inflation**, and **$3.39\times$ energy multiplication** (`78.46 J/req` vs. `23.17 J/req` on Profile B) due to repeated sequential LLM round-trips.
3. **Retrieval Saturation Knee ($k = 5$):** Increasing FAISS `top_k` from $k=1$ to $k=5$ improves recall (`0.62` $\rightarrow$ `0.94`), but **$k \ge 10$ breaks token efficiency**: prompt tokens inflate $3.9\times$–$17\times$ with **zero F1 gain** (`0.91` plateau) and higher prefill ($\text{TTFT}$) compute.
4. **Concurrency & 4 GB Memory Wall ($C \ge 4$, Models $>1.5\text{B}$):** Raising closed-loop concurrency from $C=1$ to $C=4$ on the GTX 1650 Ti causes **$p95$ tail latency to jump $2.24\times$** (`963.95 ms` $\rightarrow$ `2,154.75 ms`) and throughput to drop (`2.92` $\rightarrow$ `1.79 req/s`) due to CUDA queue serialization and GDDR6 memory-bandwidth saturation. Models $>1.5\text{B}$ (`gpt-oss:20b`, 13 GB) immediately break the 4.0 GB VRAM ceiling, proving why **Profile C (Sheshnag A100/H100)** is required.

#### Clear Engineering Recommendations
- **Latency- & Energy-Critical Production RAG:** Use **Native Python** + **`qwen2.5:1.5b`** + **`k = 3` to `5`** at **`C = 1`** on edge 4 GB GPUs (best Quality-per-Joule knee without memory-bus thrashing).
- **Complex Multi-Hop Queries Requiring High Recall:** Use **Track B LangGraph Agent** only selectively (routed via complexity classifier), since applying it uniformly multiplies energy and latency by $>3\times$.
- **Models $\ge 7\text{B}$ or High-Concurrency Serving ($C \ge 16$):** Route to **Profile C (Sheshnag A100 80 GB / H100)** using the generated Slurm scripts (`scripts/hpc/`).

---

## 8. Statistical Methodology, Energy/Carbon Modeling & Pareto Optimization

### 8.1 Energy & Carbon Equations (`benchmark/telemetry/`)
- **Trapezoidal Energy Integration:**
  $$E_{\text{Joules}} = \sum_{i=1}^{N} \frac{P_i + P_{i-1}}{2} \cdot (t_i - t_{i-1})$$
- **Operational Carbon Footprint:**
  $$\text{Carbon (gCO}_2\text{e)} = \left(\frac{E_{\text{Joules}}}{3.6 \times 10^6}\right) \times I_{\text{grid}} \times \text{PUE}$$
  with $\text{PUE} = 1.2$ and regional grid intensities: **India** ($708\text{ gCO}_2/\text{kWh}$), **US** ($385\text{ gCO}_2/\text{kWh}$), **EU** ($255\text{ gCO}_2/\text{kWh}$).

### 8.2 Statistical Rigor (`benchmark/analysis/statistics/engine.py`)
- **Non-Parametric Confidence Intervals:** 95% Bootstrap percentile intervals ($B=1000\text{–}2000$) to handle right-skewed latency distributions.
- **Hypothesis Testing:** Paired **Wilcoxon signed-rank tests** comparing frameworks against the Native baseline, paired with **Cohen's $d$** effect size and **Holm-Bonferroni** step-down correction for multiple comparisons.

### 8.3 Multi-Objective Pareto Frontier (`benchmark/analysis/pareto/frontier.py`)
Computes true mathematical **non-dominated sorting** across 5 simultaneous objectives:
- **Maximize:** Answer Quality (Token F1), Throughput (RPS)
- **Minimize:** $p95$ Latency (ms), Energy per Useful Answer (J), Cost per Useful Answer (USD)

---

## 9. Interactive Research Workbench (16-Page Dashboard & REST/SSE API)

The React 18 + TypeScript + Tailwind CSS frontend (`http://localhost:5173`) communicates live with the FastAPI backend (`http://127.0.0.1:8000`) across **16 specialized pages** in 5 operational domains:

| Domain | Pages | Live Data & Capabilities |
| :--- | :--- | :--- |
| **1. Operations** | **Overview**, **Experiment Builder**, **Run Monitor**, **Experiment History** | Live SQLite KPIs (`2,678` reqs / `368` runs), pre-flight matrix estimator + 4GB VRAM guardrails, real-time **SSE** run streaming, paginated/filterable SQLite ledger |
| **2. Comparative Analysis** | **Framework Comparison**, **Model Comparison**, **Retrieval Analysis**, **Latency & Throughput** | Stage-level latency decomposition bars, model tier VRAM footprints, $k$-depth saturation curves, concurrency saturation curves |
| **3. Systems & Energy** | **Hardware Telemetry**, **Energy, Carbon & Cost** | 1 Hz live NVML SM%/VRAM/Watts waveform (honest `0%` idle reporting), interactive India/US/EU carbon & PUE calculator |
| **4. Advanced Research** | **Agentic AI Analysis**, **Statistical Rigor**, **Pareto Explorer** | Track B Marginal Agent Tax breakdown, live `StatisticalEngine` Bootstrap CIs & Wilcoxon tests, interactive SLO constraint sliders |
| **5. Inspection & Export** | **Trace Explorer**, **Reports & Export**, **System Settings** | Microsecond span waterfall + FAISS chunk similarity inspector, live CSV download (`/api/export/csv`), Slurm bundle, Invariants A–H audit |

---

## 10. Repository Organization

```text
ragbench-x/
├── backend/
│   └── app/
│       ├── main.py                  # FastAPI control plane, SSE streaming, capabilities & Pareto APIs
│       └── api/analytics.py         # Live SQLite/DuckDB analytics, Bootstrap/Wilcoxon stats, CSV export
├── benchmark/
│   ├── adapters/                    # Native Python, LangChain LCEL, LlamaIndex, LangGraph, Replay Mode
│   ├── agentic/                     # Track B LangGraph multi-step research agent & tool guardrails
│   ├── analysis/
│   │   ├── pareto/frontier.py       # Multi-objective non-dominated Pareto sorting engine
│   │   └── statistics/engine.py     # Bootstrap CIs, paired Wilcoxon, Holm-Bonferroni, Cohen's d
│   ├── controller/                  # ExperimentRunner, WorkloadEstimator, Lifecycle, Provenance
│   ├── core/contracts/              # Frozen Pydantic schemas (Request, Response, Telemetry, RunManifest)
│   ├── serving/                     # MockInferenceClient (Profile A), OllamaClient (Profile B), ModelRegistry
│   ├── storage/
│   │   ├── metadata/db.py           # Transactional SQLite store (data/metadata/ragbench.db)
│   │   ├── parquet/                 # Snappy-compressed partitioned Parquet writer
│   │   └── duckdb/analytics.py      # In-process DuckDB OLAP query engine
│   ├── telemetry/                   # 1 Hz NVML GPU collector, psutil host collector, energy & carbon models
│   └── workloads/                   # HotpotQA pilot corpus, sliding-window chunker, FAISS IndexFlatIP, Track C cache
├── frontend/                        # React 18 + TypeScript + Vite + Tailwind CSS (16 research pages)
├── scripts/
│   ├── run_pilot_benchmark.py       # Standalone CLI benchmark runner
│   ├── run_live_gpu_experiment.py   # Profile B live GTX 1650 Ti + Ollama benchmark sweep
│   ├── test_qwen15_gpu.py           # Direct GPU + nvidia-smi verification for qwen2.5:1.5b
│   └── hpc/
│       ├── slurm_generator.py       # Profile C Slurm batch script generator
│       └── submit_sheshnag_a100_pilot.sh
├── tests/                           # Unit, contract (Fairness Invariants), integration, and e2e tests
├── docs/                            # Governance, Course Alignment, Architecture, Decisions, Risks & Limits
└── data/metadata/ragbench.db        # Recorded experimental runs (368 runs, 2,678 requests)
```

---

## 11. Quickstart, Reproducibility & Verification

### Prerequisites
- **Python 3.12** (Virtual environment configured)
- **Node.js 18+ & npm**
- **Ollama** running on port `11434` with `qwen2.5:0.5b` and `qwen2.5:1.5b` pulled (for Profile B)

### 1. Start the FastAPI Backend
```powershell
cd "E:\Data Science Study\Project\Data Science\ragbench-x"
$env:PYTHONPATH = "."
..\..\venv\Scripts\uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
# Interactive OpenAPI Docs: http://127.0.0.1:8000/docs
```

### 2. Start the React Analytics Dashboard
```powershell
cd "E:\Data Science Study\Project\Data Science\ragbench-x\frontend"
npm run dev
# Dashboard available at: http://localhost:5173
```

### 3. One-Command Experiment Reproduction (Viva Live Demo)
Regenerate the complete multi-framework benchmark, statistical analysis, Pareto frontier, and Markdown report with a **single command**:

```powershell
# Option A — Live Physical GPU Sweep (Profile B: GTX 1650 Ti + Ollama + NVML)
cd "E:\Data Science Study\Project\Data Science\ragbench-x"
..\..\venv\Scripts\python scripts/run_live_gpu_experiment.py

# Option B — Fast Deterministic End-to-End Sweep (Profile A: All 4 Frameworks + Stats + Pareto + Report)
cd "E:\Data Science Study\Project\Data Science\ragbench-x"
..\..\venv\Scripts\python scripts/run_pilot_benchmark.py
```

### 4. Automated Test Suite & Direct GPU Verification
```powershell
# Run Profile A & Fairness Contract Test Suite
cd "E:\Data Science Study\Project\Data Science\ragbench-x"
$env:PYTHONPATH = "."
..\..\venv\Scripts\pytest tests -v

# Verify Live GPU Inference & Capture nvidia-smi (qwen2.5:1.5b on GTX 1650 Ti)
..\..\venv\Scripts\python scripts/test_qwen15_gpu.py
```

---

## 12. Risks, Limitations & Threats to Validity

In accordance with **Invariant E (Honest Measurement)**, the following boundaries are explicitly documented (see [docs/RISKS_AND_LIMITATIONS.md](docs/RISKS_AND_LIMITATIONS.md)):

1. **4.0 GB VRAM Memory Wall:** Consumer hardware (GTX 1650 Ti) physically cannot host 7B–70B models or high-concurrency ($C \ge 16$) KV caches without CPU offloading or OOM. Large-model tiers are therefore routed to **Profile C (Sheshnag HPC)**.
2. **Profile C Execution Scope:** Slurm batch scripts (`scripts/hpc/submit_sheshnag_a100_pilot.sh`) are generated and verified for syntax, but have not been executed live from the Windows workstation due to the absence of local Slurm/DCGM daemons.
3. **Windows Telemetry Scope:** NVIDIA DCGM and vLLM are Linux-native; Windows local execution uses **NVML (`pynvml`) + `psutil` + Ollama (`llama-server.exe`)**.
4. **Thermal Drift Mitigation:** Consecutive GPU sweeps can raise junction temperature ($48^\circ\text{C} \rightarrow 62^\circ\text{C}+$); randomized block scheduling and cool-down intervals are used to prevent thermal throttling bias.

---

## 13. Academic Deliverables & Citation

Prepared for **DS635 — Machine Learning System Engineering** faculty evaluation at **Dhirubhai Ambani University (DAU)**.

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
