# RAGBench-X: Comprehensive 12-Phase Implementation Plan

**Course:** DS635 — Machine Learning System Engineering  
**Project:** RAGBench-X — Large-Scale Systems Benchmark for RAG and Agentic AI  
**Authoritative Scope:** 12-Phase Faculty Proposal Milestones  

---

## Phase 0: Workspace Audit, Environment Feasibility & DS635 Alignment
* **Deliverables:**
  - Audit of NVIDIA GTX 1650 Ti GPU (4GB VRAM), Python 3.12, PyTorch cu118, Ollama endpoint, Node.js.
  - Extraction and analysis of `RAGBench_X.docx` and `RAGBench_X_Problem_Statement.docx`.
  - Creation of core governance docs: `course_alignment.md`, `ENVIRONMENT_FEASIBILITY.md`, `PROJECT_REQUIREMENTS.md`, `REQUIREMENTS_TRACEABILITY.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `RISKS_AND_LIMITATIONS.md`, `ACCEPTANCE_CRITERIA.md`, `PROGRESS.md`.
* **Exit Gate:** All governance and architecture specifications completed and reviewed.

---

## Phase 1: Foundation, Schemas, Metadata Store & Feasibility Estimator
* **Deliverables:**
  - Repository structure creation (`configs/`, `backend/`, `benchmark/`, `frontend/`, `scripts/`, `tests/`, `data/`, `results/`).
  - Core Pydantic contracts: `BenchmarkRequest`, `BenchmarkResponse`, `TelemetryRecord`, `RunManifest`.
  - Configuration loader with YAML schema validation.
  - Pre-flight experimental matrix estimator (calculates total calls, runtime, token workload, matrix explosion warnings).
  - SQLite metadata database (`data/metadata/ragbench.db`) with schema for experiments, runs, and configurations.
* **Exit Gate:** `pytest tests/unit/test_contracts.py` passes with zero errors.

---

## Phase 2: Shared Retrieval, Corpus Ingestion & Evaluation System
* **Deliverables:**
  - Pilot dataset ingestion pipeline (HotpotQA multi-hop reasoning + factual QA).
  - Deterministic chunking engine with chunk hashing and SHA-256 corpus verification.
  - Sentence-Transformers vector embedding service (`all-MiniLM-L6-v2`) and FAISS index persistence.
  - Configurable top-$k$ retriever ($k \in \{1, 3, 5, 10, 20\}$) and context token budget enforcement.
  - Retrieval quality evaluator: Recall@K, Precision@K, MRR, nDCG, gold evidence coverage.
* **Exit Gate:** Known queries retrieve expected gold evidence chunks; `pytest tests/unit/test_retrieval.py` passes.

---

## Phase 3: Inference Service & Track A Native Python RAG Baseline
* **Deliverables:**
  - Standardized OpenAI-compatible inference client supporting local Ollama (`http://localhost:11434/v1`), vLLM, and external endpoints with retry and token accounting.
  - Deterministic mock inference client for fast Profile A unit testing.
  - Native Python RAG baseline adapter: zero-overhead reference implementation with microsecond monotonic stage tracing.
  - Citation tracking and source chunk attribution.
* **Exit Gate:** A single end-to-end request produces a valid answer, citations, microsecond stage spans, and an immutable Parquet trace; `pytest tests/integration/test_native_rag.py` passes.

---

## Phase 4: Benchmark Controller, Lifecycle & Concurrency Load Generator
* **Deliverables:**
  - Run lifecycle state machine (`CREATED -> VALIDATED -> QUEUED -> PREPARING -> WARMING_UP -> RUNNING -> EVALUATING -> COMPLETED`).
  - Closed-loop concurrency driver (1, 4, 16, 32, 64 concurrent workers) and open-loop arrival driver.
  - Randomized request order within test blocks to eliminate systematic thermal and queue bias.
  - Automated cool-down intervals and run cancellation handling.
* **Exit Gate:** Benchmark repeats deterministically across 3 repetitions; `pytest tests/integration/test_controller.py` passes.

---

## Phase 5: Standard RAG Framework Adapters & Fairness Contract Tests
* **Deliverables:**
  - LangChain LCEL adapter utilizing shared retriever and inference client.
  - LlamaIndex query engine adapter utilizing shared retriever and inference client.
  - LangGraph deterministic standard RAG adapter.
  - Fixed-Evidence Replay Mode to isolate orchestration latency from retrieval variance.
  - Automated contract verification test suite detecting hidden prompt changes or implicit retries.
* **Exit Gate:** All four implementations execute equivalent tasks; `pytest tests/contract/test_fairness_contract.py` passes.

---

## Phase 6: Telemetry, Observability & Energy Accounting Engine
* **Deliverables:**
  - 1 Hz host metrics collector (`psutil`: CPU % user/system, RSS memory, disk I/O).
  - 1 Hz GPU metrics collector (`NVML` / `nvidia-smi`: SM %, VRAM used, power Watts, temperature, clocks).
  - Numerical trapezoidal energy integrator ($E = \sum P_i \Delta t_i$).
  - Operational carbon emissions calculator ($I_{\text{grid}} \times \text{PUE}$) and financial rate card models.
  - Unified correlation joining request traces with hardware time-series samples.
* **Exit Gate:** Real-time host and GPU samples collected and integrated; `pytest tests/unit/test_telemetry.py` passes.

---

## Phase 7: Advanced Experiment Matrix Execution & Partitioned Storage
* **Deliverables:**
  - Execution of screening and confirmatory experiments across retrieval depths and concurrency levels.
  - Snappy-compressed partitioned Parquet dataset generation (`results/runs/<run_id>/`).
  - In-process DuckDB query layer for sub-second analytical aggregations across Parquet partitions.
* **Exit Gate:** Multi-run experiment matrix completes and Parquet datasets are queryable via DuckDB.

---

## Phase 8: Track B — Agentic RAG Workflows
* **Deliverables:**
  - Shared agent tools (`search_corpus`, `get_document_chunks`, `verify_citation`).
  - Multi-step research agent implementations (LangGraph, CrewAI).
  - Strict execution guardrails (`max_steps`, `max_llm_calls`, timeouts, loop detection).
  - Telemetry: planning steps, tool invocation timelines, token breakdown per step.
  - Agentic vs. Standard RAG comparison isolating the marginal agent tax.
* **Exit Gate:** Multi-step agent tasks execute with complete step traces; `pytest tests/integration/test_agentic.py` passes.

---

## Phase 9: Track C — Multi-Layer Caching Study
* **Deliverables:**
  - Embedding cache, retrieval result cache, and exact/semantic response cache.
  - Cache management: TTL, LRU eviction, and explicit invalidation.
  - Workload generation for repeated and semantically similar queries.
  - Measurement of hit rates, avoided latency, and avoided GPU Joules.
* **Exit Gate:** Cache hits accurately verified and measured; `pytest tests/unit/test_caching.py` passes.

---

## Phase 10: Statistical Analysis & Multi-Objective Pareto Frontier Engine
* **Deliverables:**
  - Statistical summary engine: mean, median, standard deviation, $p50, p95, p99$, and 95% bootstrap confidence intervals.
  - Hypothesis testing: paired Wilcoxon signed-rank tests, paired bootstrap differences, and Holm-Bonferroni correction.
  - Framework overhead decomposition analysis.
  - Multi-objective Pareto frontier engine: non-dominated set calculation across Quality, Throughput, $p95$ Latency, Energy/Answer, Cost/Answer with deployment constraints.
* **Exit Gate:** Analytical outputs generated directly from Parquet records; `pytest tests/unit/test_statistics.py` passes.

---

## Phase 11: Advanced Interactive Research Dashboard
* **Deliverables:**
  - 16-page React 18 + TypeScript + Vite + Tailwind CSS dashboard.
  - Real-time run monitoring and live telemetry visualization via Server-Sent Events (SSE).
  - High-density interactive Plotly charts (Quality vs. Latency, Throughput vs. Concurrency, Energy vs. Quality).
  - Interactive Pareto Explorer with objective selection and constraint filtering.
  - Request & Trace Explorer displaying individual question-level stage spans and citations.
  - Distinct, labeled Demo Mode with sample data.
* **Exit Gate:** Dashboard connects to FastAPI backend; all 16 pages render and interactive charts function cleanly.

---

## Phase 12: Final Integration, Sheshnag HPC Package & Research Report
* **Deliverables:**
  - Automated Slurm batch job generator for Sheshnag HPC cluster (`scripts/hpc/`).
  - Research report generator producing academic figures, summary tables, and markdown/HTML/PDF artifacts.
  - Comprehensive `README.md` and walkthrough documentation.
  - Full system verification and requirement completion matrix update.
* **Exit Gate:** All feasible requirements tested with passing verification evidence; HPC limitations explicitly documented.
