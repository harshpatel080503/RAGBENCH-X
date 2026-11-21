# RAGBench-X: Acceptance Criteria & Definition of Done

**Course:** DS635 — Machine Learning System Engineering  
**Project:** RAGBench-X — Large-Scale Systems Benchmark for RAG and Agentic AI  

---

## 1. Global Definition of Done (DoD)

A milestone or feature is considered **DONE** and eligible for status `TESTED` if and only if all of the following criteria are satisfied:
1. **Source Code Implementation:** Code is written cleanly according to PEP 8 / TypeScript standards, fully typed, and modularly integrated into the repository.
2. **Deterministic Automated Tests:** Accompanying unit, integration, or contract tests pass cleanly (`pytest` / `npm test`) with zero skipped assertions disguised as passes.
3. **Reproducibility Manifests:** Any generated benchmark data includes cryptographic hashes (corpus, index, prompt) and environment metadata.
4. **Honest Telemetry:** Telemetry data records actual execution metrics without simulated or hardcoded values presented as real measurements.
5. **Traceability:** Results are logged in immutable Parquet format and registered in SQLite metadata.
6. **Documentation Updated:** `docs/PROGRESS.md`, `docs/REQUIREMENTS_TRACEABILITY.md`, and `docs/DECISIONS.md` are updated to reflect the new state.

---

## 2. Phase-by-Phase Acceptance Gates

### Phase 0: Discovery, Planning & Course Alignment
* [x] Authoritative reference documents (`RAGBench_X.docx`, `RAGBench_X_Problem_Statement.docx`) extracted and reviewed.
* [x] Environment audit completed (GTX 1650 Ti 4GB VRAM, Ollama active, Python 3.12, Node.js).
* [x] Course alignment document created, mapping DAU DS635 syllabus modules to project subsystems.
* [x] Initial architecture, decisions, requirements traceability, and implementation plan created and reviewed.

### Phase 1: Foundation, Schemas & Configuration Engine
* [ ] Pydantic data contracts (`BenchmarkRequest`, `BenchmarkResponse`, `TelemetryRecord`) implemented and validated.
* [ ] Experiment configuration schema and YAML loader implemented with strict validation.
* [ ] Pre-flight workload and feasibility estimator implemented with matrix explosion warnings.
* [ ] SQLite metadata database initialized with migration scripts.
* [ ] Unit test suite passing (`pytest tests/unit/test_contracts.py`).

### Phase 2: Shared Retrieval & Corpus Management
* [ ] HotpotQA multi-hop dataset downloader, parser, and split manager implemented.
* [ ] Chunking engine with deterministic chunk IDs and SHA-256 corpus hashing.
* [ ] Vector embedding pipeline (`sentence-transformers`) and persistent FAISS indexing.
* [ ] Retrieval engine supporting configurable depth $k \in \{1, 3, 5, 10, 20\}$ and context token limits.
* [ ] Retrieval quality evaluator implemented (Recall@K, Precision@K, MRR, nDCG).
* [ ] Unit and integration tests passing (`pytest tests/unit/test_retrieval.py`).

### Phase 3: LLM Inference Client & Track A Native RAG Baseline
* [ ] Standardized OpenAI-compatible inference client implemented with retry policies and token accounting.
* [ ] Deterministic mock client implemented for Profile A testing.
* [ ] Track A Native Python RAG pipeline implemented with microsecond monotonic span tracing.
* [ ] Single end-to-end RAG request produces valid answer, citations, stage spans, and Parquet trace.
* [ ] Integration tests passing (`pytest tests/integration/test_native_rag.py`).

### Phase 4: Benchmark Controller, Lifecycle & Load Generator
* [ ] State machine implemented (`CREATED -> QUEUED -> WARMING_UP -> RUNNING -> EVALUATING -> COMPLETED`).
* [ ] Closed-loop concurrency driver (workers: 1, 4, 16, 32, 64) and open-loop arrival driver.
* [ ] Randomization of request order within blocks to prevent systematic queue bias.
* [ ] Run cancellation, timeout handling, and partial failure preservation.
* [ ] Integration tests passing (`pytest tests/integration/test_controller.py`).

### Phase 5: Standard RAG Adapters & Fairness Verification
* [ ] LangChain LCEL adapter implemented using shared retrieval and inference.
* [ ] LlamaIndex query engine adapter implemented using shared retrieval and inference.
* [ ] LangGraph deterministic standard RAG adapter implemented.
* [ ] Fixed-Evidence Replay Mode implemented to isolate orchestration latency from retrieval variance.
* [ ] Fairness contract tests passing (`pytest tests/contract/test_fairness_contract.py`).

### Phase 6: Telemetry, Observability & Energy Accounting
* [ ] 1 Hz host metrics collector (`psutil`: CPU %, RSS memory, disk I/O).
* [ ] 1 Hz GPU metrics collector (`NVML` / `nvidia-smi`: SM %, VRAM, power draw, temperature, clocks).
* [ ] Trapezoidal numerical energy integrator ($E = \sum P_i \Delta t_i$).
* [ ] Operational carbon emissions model ($I_{\text{grid}} \times \text{PUE}$) and financial rate card models.
* [ ] Telemetry integration tests passing (`pytest tests/unit/test_telemetry.py`).

### Phase 7: Advanced Experiment Matrix Execution
* [ ] Factorial screening and confirmatory runs executing safely under Profile A and Profile B.
* [ ] Parquet partitioned storage with Snappy compression verified.
* [ ] DuckDB zero-copy queries on Parquet datasets verified.

### Phase 8: Track B Agentic RAG Workflows
* [ ] Shared agent tools implemented (`search_corpus`, `get_document_chunks`, `verify_citation`).
* [ ] Multi-step agentic research workflows implemented (LangGraph, CrewAI).
* [ ] Agent execution controls enforced (`max_steps`, `max_llm_calls`, timeouts).
* [ ] Marginal agent tax evaluated (additional tokens, latency, Joules per successful task).

### Phase 9: Track C Multi-Layer Caching Study
* [ ] Query embedding cache, retrieval cache, and response cache implemented.
* [ ] Hit rate, avoided latency, and avoided energy evaluated across repeated/semantic workloads.

### Phase 10: Statistical Analysis & Pareto Frontier Engine
* [ ] Bootstrap confidence intervals (95% CI) and paired Wilcoxon signed-rank tests implemented.
* [ ] Framework overhead decomposition calculated.
* [ ] True non-dominated Pareto frontier engine implemented with operational constraint filtering.

### Phase 11: Advanced Interactive Research Dashboard
* [ ] Complete 16-page React + TypeScript + Tailwind + Plotly dashboard implemented.
* [ ] Live run monitoring via Server-Sent Events (SSE).
* [ ] Interactive Pareto frontier visualization and configuration recommender.
* [ ] Clearly labeled, distinct Demo Mode with sample data.

### Phase 12: Final Integration, HPC Scripts & Academic Report
* [ ] Automated Slurm batch job generator for Sheshnag HPC cluster.
* [ ] Research report generator producing academic figures, summary tables, and reproducible findings.
* [ ] Full test suite passing across all components.
