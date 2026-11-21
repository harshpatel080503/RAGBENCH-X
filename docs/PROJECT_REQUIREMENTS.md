# RAGBench-X: Project Requirements Specification

**Course:** DS635 — Machine Learning System Engineering  
**Project:** RAGBench-X — Large-Scale Systems Benchmark for RAG and Agentic AI  
**Authoritative Sources:** `references/RAGBench_X.docx` & `references/RAGBench_X_Problem_Statement.docx`  
**Version:** 1.0.0-PROD  

---

## 1. System Mission & Invariants

RAGBench-X is a scientific benchmarking platform designed to quantify the trade-offs among **Answer Quality**, **Retrieval Effectiveness**, **Service Latency**, **System Throughput**, **Hardware Utilization**, **Token Consumption**, **Energy Consumption**, **Carbon Footprint**, and **Monetary Cost** across RAG and Agentic AI architectures.

### Scientific Invariants
* **Invariant A (Functional Comparability):** All compared systems must implement an equivalent logical task and receive identical prompts, corpus, chunking, and decoding parameters.
* **Invariant B (Shared Infrastructure):** When framework overhead is the variable under test, all adapters MUST route through the exact same shared embedding index, retrieval engine, and inference endpoint.
* **Invariant C (Strict Reproducibility):** Every run must capture a deterministic manifest containing Git SHA, corpus hash, index hash, model revision, hardware telemetry parameters, and random seeds.
* **Invariant D (Audit Traceability):** Every aggregated number displayed on a chart or table must be traceable to individual `request_id` and `trace_id` event records in immutable Parquet storage.
* **Invariant E (Honest Measurement):** Telemetry must clearly distinguish between `MEASURED`, `ESTIMATED`, `SIMULATED`, and `UNAVAILABLE`.
* **Invariant F (State Isolation):** Cold-start runs and steady-state warmed runs must never be averaged together without explicit labeling.
* **Invariant G (Failure Visibility):** Timeouts, HTTP errors, context truncation, and empty answers must be preserved in error logs and included in capacity and reliability metrics.
* **Invariant H (Statistical Rigor):** Claims of superiority must be supported by confidence intervals, effect sizes, and multi-comparison corrections (Holm-Bonferroni).

---

## 2. Functional Requirements by Subsystem

### 2.1 Shared Data & Retrieval System (SRS-RET)
* **REQ-RET-01:** Support automated ingestion, validation, and chunking of reference datasets (HotpotQA multi-hop reasoning as primary pilot, plus extended factual QA).
* **REQ-RET-02:** Frozen corpus indexing using Sentence-Transformers (`all-MiniLM-L6-v2` or `bge-small-en-v1.5`) and FAISS vector index serialization with cryptographic checksums (SHA-256).
* **REQ-RET-03:** Configurable retrieval depth ($k \in \{1, 3, 5, 10, 20\}$) and explicit context token budget enforcement.
* **REQ-RET-04:** Optional cross-encoder reranker stage with isolated timing, ranking delta, and compute accounting.
* **REQ-RET-05:** Retrieval evaluation metrics: Recall@K, Precision@K, MRR, nDCG, and gold evidence chunk coverage.

### 2.2 LLM Serving & Model Management (SRS-INF)
* **REQ-INF-01:** Standardized OpenAI-compatible inference client supporting local serving engines (Ollama, vLLM, llama-cpp) and hosted APIs.
* **REQ-INF-02:** Support for three model tiers: Small (1–4B), Medium (7–14B), and Large (20B+) from compatible open-weight model families (e.g., Qwen2.5, Llama-3).
* **REQ-INF-03:** Strict decoding parameter enforcement: temperature, top-$p$, max tokens, stop sequences, and deterministic seed.
* **REQ-INF-04:** Granular token accounting: exact prompt tokens, completion tokens, time-to-first-token (TTFT), and time-per-output-token (TPOT).
* **REQ-INF-05:** Clear segregation between local GPU execution and remote API execution.

### 2.3 Track A — Standard RAG Framework Adapters (SRS-TRKA)
* **REQ-TRKA-01 (Native Python):** Un-abstracted reference implementation measuring baseline retrieval, prompt assembly, and inference without framework overhead.
* **REQ-TRKA-02 (LangChain):** Matched LCEL / chain implementation utilizing the shared retriever and inference client.
* **REQ-TRKA-03 (LlamaIndex):** Matched query engine implementation utilizing the shared index and inference client.
* **REQ-TRKA-04 (LangGraph RAG):** Deterministic state-graph implementation of the standard RAG pipeline without autonomous branching.
* **REQ-TRKA-05 (Replay Mode):** Support fixed-evidence replay where identical pre-retrieved context chunks are fed to all adapters to isolate pure orchestration overhead from retrieval variance.

### 2.4 Track B — Agentic RAG Framework Adapters (SRS-TRKB)
* **REQ-TRKB-01:** Standardized multi-step research task: plan, multi-hop retrieval, cross-document evidence synthesis, citation verification, and answer formatting.
* **REQ-TRKB-02:** Standardized tool interfaces: `search_corpus`, `get_document_chunks`, `verify_citation`, `check_evidence`.
* **REQ-TRKB-03:** Framework implementations in LangGraph, CrewAI, AutoGen, and LlamaIndex Workflows.
* **REQ-TRKB-04:** Execution guardrails: configurable `max_steps`, `max_llm_calls`, `max_tool_calls`, timeout budgets, and loop detection.
* **REQ-TRKB-05:** Telemetry: full step trace, tool invocation timeline, input/output token breakdown per step, and task completion verification.

### 2.5 Track C — Caching Subsystem (SRS-TRKC)
* **REQ-TRKC-01:** Modular cache layers: query embedding cache, retrieval result cache, prompt/prefix KV-cache, and exact/semantic response cache.
* **REQ-TRKC-02:** Cache management: configurable TTL, max entries, LRU eviction, and explicit cache invalidation.
* **REQ-TRKC-03:** Workload testing: repeated query suites, shared prefix suites, and semantic paraphrase suites.
* **REQ-TRKC-04:** Evaluation: hit rate, avoided latency, avoided GPU Joules, avoided monetary cost, and staleness/correctness verification.

### 2.6 Benchmark Controller & Load Generator (SRS-CTL)
* **REQ-CTL-01:** Full experiment lifecycle state machine: `CREATED -> VALIDATED -> QUEUED -> PREPARING -> WARMING_UP -> RUNNING -> EVALUATING -> COMPLETED / FAILED / CANCELLED`.
* **REQ-CTL-02:** Load generation: Closed-loop concurrency (1, 4, 16, 32, 64 concurrent workers) and Open-loop arrival rate (Poisson / constant rate).
* **REQ-CTL-03:** Randomized execution order within experimental blocks to mitigate thermal and background drift.
* **REQ-CTL-04:** Pre-execution workload estimator calculating total calls, expected runtime, and safety warnings to prevent combinatorial explosion.
* **REQ-CTL-05:** Minimum 3 independent repetitions per retained experimental cell.

### 2.7 Telemetry & Observability Plane (SRS-TEL)
* **REQ-TEL-01:** Monotonic timestamped request-level span instrumentation: adapter overhead, query embedding, retrieval, reranking, prompt build, queueing, TTFT, decode, and response formatting.
* **REQ-TEL-02:** Host monitoring via `psutil`: CPU % (user/system), RSS memory, disk I/O, process count, at 1 Hz sampling.
* **REQ-TEL-03:** GPU monitoring via NVML / `nvidia-smi` / DCGM: SM utilization, VRAM used, temperature, clocks, and power draw (Watts) at 1 Hz sampling.
* **REQ-TEL-04:** Energy integration: trapezoidal numerical integration of power samples over the active benchmark window:
  $$E = \sum_{i=1}^{N} \frac{P_i + P_{i-1}}{2} \cdot (t_i - t_{i-1})$$
* **REQ-TEL-05:** Carbon modeling: operational emissions using grid carbon intensity ($I_{\text{grid}}$ in $\text{gCO}_2\text{e/kWh}$) and $\text{PUE}$ parameters:
  $$\text{Carbon} = \left(\frac{E_{\text{Joules}}}{3.6 \times 10^6}\right) \times I_{\text{grid}} \times \text{PUE}$$
* **REQ-TEL-06:** Configurable financial cost models: GPU-hour rate card, cloud API token pricing, and storage allocation.

### 2.8 Evaluation & Statistical Engine (SRS-STAT)
* **REQ-STAT-01:** Ground-truth answer quality: Exact Match (EM), Token F1, citation precision/recall, and faithfulness.
* **REQ-STAT-02:** Statistical summaries: Mean, median, standard deviation, $p50$, $p95$, $p99$, and 95% bootstrap confidence intervals.
* **REQ-STAT-03:** Hypothesis testing: Paired Wilcoxon signed-rank tests, paired bootstrap differences, and Holm-Bonferroni correction for multiple comparisons.
* **REQ-STAT-04:** Diminishing returns & saturation analysis: quality gain per additional retrieved chunk, token, and watt.

### 2.9 Multi-Objective Pareto Frontier Engine (SRS-PAR)
* **REQ-PAR-01:** True non-dominated Pareto filtering across arbitrary subsets of objectives: Maximize Quality, Maximize Throughput, Minimize $p95$ Latency, Minimize Energy/Answer, Minimize Cost/Answer.
* **REQ-PAR-02:** Support operational constraints (e.g., Quality $\ge 0.75$, $p95 \le 1500\text{ms}$, Memory $\le 4\text{GB}$).
* **REQ-PAR-03:** Frontier visualization and configuration recommendation engine explaining dominance rationale.

### 2.10 Storage & Provenance Layer (SRS-STO)
* **REQ-STO-01:** Transactional metadata storage using SQLite / DuckDB for experiments, runs, and configurations.
* **REQ-STO-02:** Immutable Parquet datasets partitioned by `experiment_id` and `run_id` for raw request traces and hardware samples.
* **REQ-STO-03:** Fast analytical querying across Parquet partitions via DuckDB.

### 2.11 Backend REST API (SRS-API)
* **REQ-API-01:** Comprehensive FastAPI backend with OpenAPI documentation covering Health, Registries, Experiments, Runs, Telemetry, Results, Pareto, and Reports.
* **REQ-API-02:** Real-time event streaming for run progress and live telemetry via Server-Sent Events (SSE) or WebSockets.
* **REQ-API-03:** Safe execution controls: configuration validation, run cancellation, and strict input sanitization.

### 2.12 Advanced Frontend Dashboard (SRS-UI)
* **REQ-UI-01:** Professional 16-page responsive React + TypeScript application with Tailwind CSS and accessible component architecture.
* **REQ-UI-02:** Pages: Overview, Experiment Builder, Run Monitor, Experiment History, Framework Comparison, Model Comparison, Retrieval Analysis, Latency & Throughput, Hardware & Resources, Energy & Carbon & Cost, Agentic AI Analysis, Statistical Analysis, Pareto Explorer, Request & Trace Explorer, Reports & Export, System Settings.
* **REQ-UI-03:** Interactive Plotly charts with units, error bars, tooltips, and export capabilities.
* **REQ-UI-04:** Distinct, labeled Demo Mode with sample data that never contaminates scientific result storage.

### 2.13 Reproducibility & Research Reporting (SRS-REP)
* **REQ-REP-01:** Automated research report generator producing academic figures, summary tables, methodology writeups, and statistical conclusions.
* **REQ-REP-02:** One-click export of reproducibility packages: configuration YAMLs, corpus/index hashes, raw Parquet traces, and environment manifests.
