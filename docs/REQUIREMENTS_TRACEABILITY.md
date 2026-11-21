# RAGBench-X: Requirements Traceability Matrix (RTM)

**Course:** DS635 — Machine Learning System Engineering  
**Institution:** Dhirubhai Ambani University (DAU)  
**Project Group:** Infraglyph  
**Last Updated:** 2026-11-21  
**Test Suite Status:** 41 Passed, 0 Failed, 0 Skipped (`pytest Data Science\ragbench-x\tests`)  
**Frontend Status:** Production Build Successful (`npm run build`, 1521 modules transformed)  

---

## Status Legend
- `TESTED`: Code implemented, modularly integrated, and verified with passing unit/integration/contract/e2e tests and logged execution evidence.
- `IMPLEMENTED`: Code written and integrated.
- `IN_PROGRESS`: Currently under active work.
- `BLOCKED`: Dependent on unavailable external infrastructure.

---

## Complete Traceability Matrix

| Req ID | Requirement Description | Source Doc / Section | Priority | Implementation Module | Verification Test Suite | Status | Evidence / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DOC-001** | DS635 Course Alignment | Prompt §1.3 | P0 | `docs/course_alignment.md` | Inspection | **TESTED** | Mapped to DAU DS635 syllabus (Modules 1–5). |
| **DOC-002** | Hardware & Feasibility Audit | Prompt §2 | P0 | `docs/ENVIRONMENT_FEASIBILITY.md` | Inspection | **TESTED** | GTX 1650 Ti 4GB VRAM + Ollama verified. |
| **DOC-003** | Requirements & Traceability | Prompt §2 | P0 | `docs/PROJECT_REQUIREMENTS.md`, `RTM.md` | Inspection | **TESTED** | Authoritative requirements mapped from docx. |
| **DOC-004** | Target Architecture & Design | Prompt §4 | P0 | `docs/ARCHITECTURE.md` | Inspection | **TESTED** | Complete system design & sequence diagrams. |
| **SCH-001** | Standard Data Contract: Request | Proposal §6.1 | P0 | `benchmark/core/contracts/request.py` | `tests/unit/test_contracts.py` | **TESTED** | `BenchmarkRequest` schema, frozen config. |
| **SCH-002** | Standard Data Contract: Response | Proposal §6.2 | P0 | `benchmark/core/contracts/response.py` | `tests/unit/test_contracts.py` | **TESTED** | `BenchmarkResponse`, microsecond StageTimings. |
| **SCH-003** | Telemetry & Event Schema | Proposal §7 | P0 | `benchmark/core/contracts/telemetry.py` | `tests/unit/test_contracts.py` | **TESTED** | SpanRecord, GPUSample, PowerSample, Manifest. |
| **RET-001** | Dataset Ingestion & Validation | Proposal §7.2 | P0 | `benchmark/workloads/datasets/hotpot_loader.py` | `tests/unit/test_retrieval.py` | **TESTED** | HotpotQA pilot loader (50 items & distractors).|
| **RET-002** | Corpus Chunking & Hashing | Proposal §7.2 | P0 | `benchmark/core/retrieval/chunker.py` | `tests/unit/test_retrieval.py` | **TESTED** | Deterministic chunk IDs, SHA-256 corpus hash. |
| **RET-003** | Vector Embeddings & FAISS Index | Proposal §8 | P0 | `benchmark/core/retrieval/vector_store.py` | `tests/unit/test_retrieval.py` | **TESTED** | FAISS `IndexFlatIP`, deterministic fallback. |
| **RET-004** | Top-K Retrieval & Depth Sweeps | Proposal §8.1 | P0 | `benchmark/core/retrieval/retriever.py` | `tests/unit/test_retrieval.py` | **TESTED** | Top-K sweeps, context budgeting truncation. |
| **RET-005** | Retrieval Quality Evaluator | Proposal §8.3 | P0 | `benchmark/core/evaluation/retrieval_eval.py` | `tests/unit/test_retrieval.py` | **TESTED** | Recall@K, Precision@K, MRR, nDCG@K. |
| **INF-001** | Model Registry & Specifications | Proposal §9.1 | P0 | `benchmark/serving/model_registry/` | `tests/integration/test_api.py` | **TESTED** | Small, Medium, Large tiers, profile tagging. |
| **INF-002** | OpenAI-Compatible Client | Proposal §9.3 | P0 | `benchmark/serving/clients/openai_client.py` | `tests/integration/test_api.py` | **TESTED** | Ollama/vLLM HTTP endpoint client. |
| **INF-003** | Controlled Generation Settings | Proposal §9.4 | P0 | `benchmark/serving/clients/base.py` | `tests/contract/test_fairness_contract.py` | **TESTED** | Pinned temp=0, top_p=1.0, seed=42. |
| **INF-004** | Deterministic Mock Inference | Prompt §22 | P0 | `benchmark/serving/clients/mock_client.py` | `tests/integration/test_native_rag.py` | **TESTED** | Analytical TTFT/TPOT physics simulation. |
| **TRK-001** | Base Framework Adapter Interface | Proposal §6.3 | P0 | `benchmark/adapters/base.py` | `tests/contract/test_fairness_contract.py` | **TESTED** | Abstract `BaseAdapter` with monotonic stages. |
| **TRK-002** | Track A: Native Python RAG | Proposal §10 | P0 | `benchmark/adapters/native/native_rag.py` | `tests/integration/test_native_rag.py` | **TESTED** | Zero-overhead reference baseline (0.22ms tax). |
| **TRK-003** | Track A: LangChain Adapter | Proposal §10 | P0 | `benchmark/adapters/langchain/lc_adapter.py` | `tests/contract/test_fairness_contract.py` | **TESTED** | Matched LCEL pipeline with timing isolation. |
| **TRK-004** | Track A: LlamaIndex Adapter | Proposal §10 | P1 | `benchmark/adapters/llamaindex/li_adapter.py`| `tests/contract/test_fairness_contract.py` | **TESTED** | Query engine synthesis timing isolation. |
| **TRK-005** | Track A: LangGraph Standard RAG | Proposal §10 | P1 | `benchmark/adapters/langgraph/lg_rag.py` | `tests/contract/test_fairness_contract.py` | **TESTED** | Deterministic state graph RAG. |
| **TRK-006** | Fixed-Evidence Replay Mode | Proposal §10 | P0 | `benchmark/core/retrieval/replay.py` | `tests/integration/test_native_rag.py` | **TESTED** | Bypasses retrieval variance across runs. |
| **TRK-007** | Contract Verification Tests | Proposal §6.4 | P0 | `tests/contract/test_fairness_contract.py` | `pytest tests/contract` | **TESTED** | Verifies prompt and schema consistency. |
| **TRK-008** | Track B: Shared Agentic Tools | Proposal §11.2| P1 | `benchmark/agentic/tools/shared_tools.py` | `tests/integration/test_agentic.py` | **TESTED** | search_corpus, get_document_chunks, verify. |
| **TRK-009** | Track B: LangGraph Multi-Hop Agent | Proposal §11 | P1 | `benchmark/agentic/workflows/langgraph_agent.py`| `tests/integration/test_agentic.py` | **TESTED** | Multi-step research state graph with loop safety.|
| **TRK-010** | Track B: Multi-Agent Adapter | Proposal §11 | P2 | `benchmark/adapters/agent_adapters/multi_agent.py` | `tests/integration/test_agentic.py` | **TESTED** | Track B adapter wrapper. |
| **TRK-011** | Track C: Multi-Layer Cache Study | Proposal §12 | P2 | `benchmark/core/caching/cache_manager.py` | `tests/unit/test_caching.py` | **TESTED** | Embedding, retrieval, response cache + LRU. |
| **CTL-001** | Experiment Config Validator | Proposal §13.1| P0 | `benchmark/controller/manifests/config.py` | `tests/unit/test_estimator.py` | **TESTED** | Pydantic schema with SHA-256 config hashing. |
| **CTL-002** | Run Lifecycle State Machine | Proposal §13.2| P0 | `benchmark/controller/lifecycle/state.py` | `tests/unit/test_lifecycle.py` | **TESTED** | Validates legal and illegal state transitions. |
| **CTL-003** | Concurrency & Queue Scheduler | Proposal §13.3| P0 | `benchmark/controller/scheduling/scheduler.py` | `tests/integration/test_controller.py` | **TESTED** | Closed-loop asyncio.Semaphore driver. |
| **CTL-004** | Pre-Flight Feasibility Estimator | Proposal §13.7| P0 | `benchmark/controller/scheduling/estimator.py` | `tests/unit/test_estimator.py` | **TESTED** | Combinations, tokens, time, 4GB VRAM alerts. |
| **TEL-001** | Stage-Level Request Tracing | Proposal §14.1| P0 | `benchmark/telemetry/tracing/tracer.py` | `tests/unit/test_telemetry.py` | **TESTED** | Hierarchical monotonic span tracer. |
| **TEL-002** | Host Telemetry Collector | Proposal §14.3| P0 | `benchmark/telemetry/host/collector.py` | `tests/unit/test_telemetry.py` | **TESTED** | 1 Hz psutil CPU/RAM sampler. |
| **TEL-003** | GPU Telemetry Collector | Proposal §14.4| P0 | `benchmark/telemetry/gpu/collector.py` | `tests/unit/test_telemetry.py` | **TESTED** | 1 Hz NVML/nvidia-smi VRAM/power/temp sampler. |
| **TEL-004** | Energy Integration & Modeling | Proposal §14.5| P0 | `benchmark/telemetry/power/energy.py` | `tests/unit/test_telemetry.py` | **TESTED** | Trapezoidal power integration ($E = \int P dt$).|
| **TEL-005** | Carbon & Cost Accounting | Proposal §15.7| P0 | `benchmark/analysis/energy/carbon_cost.py` | `tests/unit/test_telemetry.py` | **TESTED** | Regional grid carbon (India/US/EU) & PUE 1.2. |
| **MET-001** | Quality Metrics (EM, F1, Citations)| Proposal §15.1| P0 | `benchmark/core/evaluation/retrieval_eval.py` | `tests/unit/test_retrieval.py` | **TESTED** | Exact match, token F1, citation recall. |
| **MET-002** | Latency & Tail Percentiles | Proposal §15.3| P0 | `benchmark/analysis/statistics/engine.py` | `tests/unit/test_statistics.py` | **TESTED** | p50, p95, p99, mean, std dev. |
| **MET-003** | Throughput & Goodput Engine | Proposal §15.4| P0 | `benchmark/storage/duckdb/analytics.py` | `tests/integration/test_storage.py` | **TESTED** | RPS, tokens/sec, failure rates. |
| **STA-001** | Statistical Analysis & Bootstrap | Proposal §16 | P0 | `benchmark/analysis/statistics/engine.py` | `tests/unit/test_statistics.py` | **TESTED** | 95% Bootstrap CIs, Wilcoxon test, Holm FWER. |
| **STA-002** | Framework Overhead Decomposition | Proposal §16.1| P0 | `benchmark/analysis/statistics/overhead.py` | `tests/unit/test_statistics.py` | **TESTED** | Framework minus Native baseline decomposition. |
| **PAR-001** | Multi-Objective Pareto Frontier | Proposal §17 | P0 | `benchmark/analysis/pareto/frontier.py` | `tests/unit/test_pareto.py`, `test_e2e` | **TESTED** | Non-dominated sorting & constraint filtering. |
| **STO-001** | Parquet Immutability & DuckDB | Proposal §18 | P0 | `benchmark/storage/` | `tests/integration/test_storage.py` | **TESTED** | Snappy Parquet writer & in-process DuckDB. |
| **API-001** | FastAPI Core Application | Proposal §19 | P0 | `backend/app/main.py` | `tests/integration/test_api.py` | **TESTED** | Health, Registries, Validate, Execute, Pareto. |
| **DSH-001** | React Dashboard Skeleton | Proposal §20 | P0 | `frontend/` | `npm run build` | **TESTED** | Vite + React + Tailwind + Header/Sidebar. |
| **DSH-002** | 16 Analytics Pages & Views | Proposal §20.3| P0 | `frontend/src/pages/` | `npm run build` (1521 modules) | **TESTED** | All 16 specialized research pages implemented. |
| **HPC-001** | Sheshnag Slurm Batch Generator | Proposal §22 | P1 | `scripts/hpc/slurm_generator.py` | E2E & generation verification | **TESTED** | Generates Slurm sbatch with DCGM profiler. |
| **REP-001** | Research Report Generator | Proposal §21 | P0 | `benchmark/analysis/reporting/generator.py` | `tests/e2e/test_end_to_end_benchmark.py` | **TESTED** | Generates academic Markdown research report. |
