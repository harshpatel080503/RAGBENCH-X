# DS635 Course Alignment: Machine Learning System Engineering

**Institution:** Dhirubhai Ambani University (DAU)  
**Course:** DS635 — Machine Learning System Engineering  
**Instructor Reference:** Prof. Ankush Chander (`http://ds635.ankushchander.com` / `https://github.com/Ankush-Chander/DS635-ml-system-engineering`)  
**Project Group:** Infraglyph  
**Project:** RAGBench-X — A Large-Scale Systems Benchmark for RAG and Agentic AI  

---

## 1. Pedagogical Objective
RAGBench-X is engineered not merely as an application of Generative AI or an off-the-shelf chatbot, but as an empirical ML Systems Engineering investigation. It directly applies, validates, and measures the core principles taught throughout DS635, treating the entire LLM serving, retrieval, and orchestration pipeline as an experimental systems object.

Below is the formal mapping of each DS635 course module and lecture topic to its implementation and evaluation within RAGBench-X.

---

## 2. Topic-by-Topic Course Alignment

### Module 1: Traditional Software Systems vs. ML Systems
* **DS635 Core Principle:** Behavior is learned rather than statically specified; ML systems entail complex feedback loops, stochastic outputs, hidden data dependencies, and strict requirements for data provenance, versioning, and observability.
* **RAGBench-X Implementation:**
  - **Deterministic Experiment Manifests:** Pinned Git hashes, corpus hashes (SHA-256), index checksums, tokenizer revisions, model weights hashes, and frozen prompt templates.
  - **Cold-Start vs. Steady-State Segregation:** Disentangles initialization/compilation artifacts from warmed steady-state performance.
  - **Observability Plane:** Continuous telemetry correlating per-request traces (`trace_id`, `request_id`) with hardware-level metrics rather than relying solely on post-hoc accuracy.

### Module 2: Accelerator Architecture, Memory Hierarchy, and the Roofline Model
* **DS635 Core Principle (Lectures 2, 3/4, 7, 8):**
  - Accelerators exist because matrix operations are bounded by memory bandwidth rather than raw compute.
  - The Memory Wall: Arithmetic Intensity (FLOPs/byte) dictates whether an operation is compute-bound or memory-bound under the Roofline Model.
  - Autoregressive LLM decode is memory bandwidth-bound (low arithmetic intensity, reading weights for every single token generated), while prompt prefill is compute-bound (GEMM across batched prompt tokens).
  - The GPU memory hierarchy (HBM/VRAM, L2 cache, shared memory, register files) and coalescing constraints.
* **RAGBench-X Implementation:**
  - **Prefill vs. Decode Disentanglement:** Measures Time-To-First-Token (TTFT, prefill phase) separately from Time-Per-Output-Token (TPOT / inter-token latency, autoregressive decode phase).
  - **Context Length & Retrieval Depth Sweeps ($k \in \{1, 3, 5, 10, 20\}$):** Directly measures how expanding prompt token context shifts the prefill compute workload and impacts KV cache memory residency.
  - **Roofline Analysis & Hardware Telemetry:** Tracks GPU memory occupancy, SM utilization, memory controller activity, and clock throttle events using NVML/DCGM telemetry.

### Module 3: LLM Inference Optimization, KV Cache, and Serving Dynamics
* **DS635 Core Principle (Lectures 9/10, 11/12, 13/14, 27/28):**
  - **Inference Metrics:** TTFT, TPOT, Model FLOPs Utilization (MFU), Model Bandwidth Utilization (MBU), and goodput under SLO constraints.
  - **KV Cache Memory Footprint:** The memory scaling of key-value activations across layers, attention heads, head dimensions, batch size, and sequence length ($2 \times 2 \times n_{\text{layers}} \times n_{\text{heads}} \times d_{\text{head}} \times L_{\text{seq}} \times \text{bytes}$).
  - **Continuous Batching & Queueing Dynamics:** Under multi-tenant concurrent traffic, queueing delays accumulate and tail latency ($p95, p99$) explodes before mean throughput saturates.
  - **Decoding Parameters:** Temperature reshaping of logits, top-$k$, top-$p$ nucleus sampling, greedy search vs. stochastic decoding.
* **RAGBench-X Implementation:**
  - **Load Driving Modes:** Implements both closed-loop concurrency (1, 4, 16, 32, 64 concurrent users) and open-loop arrival rates (Poisson/constant arrival) to capture server queue saturation.
  - **KV Cache Reuse & Prefix Caching:** Benchmarks cache hit rates, avoided TTFT latency, and memory overhead when serving repeated and semantically similar queries.
  - **Strict Decoding Fairness:** Freezes temperature, top-$p$, max output tokens, and seed across all framework adapters to isolate orchestration overhead from stochastic decoding variability.

### Module 4: Orchestration Overhead & Agentic Systems Tax
* **DS635 Core Principle:** Abstractions introduce real hardware costs. High-level agent and RAG frameworks add serialization, intermediate prompt transformations, implicit retries, tool routing latency, and multiple round-trips to the inference engine.
* **RAGBench-X Implementation:**
  - **Native Python Baseline:** Implements an un-abstracted, minimal RAG reference pipeline to establish the theoretical lower bound of orchestration overhead.
  - **Component Latency Decomposition:**
    $$\text{Latency}_{\text{total}} = \tau_{\text{embed}} + \tau_{\text{retrieve}} + \tau_{\text{rerank}} + \tau_{\text{prompt}} + \tau_{\text{queue}} + \tau_{\text{prefill}} + \tau_{\text{decode}} + \tau_{\text{adapter\_tax}}$$
  - **Marginal Agent Tax:** Formally isolates the token, latency, energy, and dollar costs of multi-step agentic planning (LangGraph, CrewAI, AutoGen) compared to single-turn standard RAG.

### Module 5: Sustainable ML Systems (Energy, Carbon, and Cost Economics)
* **DS635 Core Principle:** Modern ML systems engineering requires optimizing multi-objective Pareto frontiers spanning Quality, Latency, Throughput, Joules, and Monetary Cost.
* **RAGBench-X Implementation:**
  - **Hardware Energy Integration:** Integrates power samples $P_i$ across duration $\Delta t_i$ ($E = \sum P_i \Delta t_i$) over active execution windows.
  - **Emissions Modeling:** Computes operational carbon emissions ($\text{gCO}_2\text{e}$) using regionally calibrated grid carbon intensity factors ($I_{\text{grid}}$) and Power Usage Effectiveness ($\text{PUE}$).
  - **Pareto Efficiency:** Computes true non-dominated frontiers across Quality, $p95$ Latency, Energy/Answer, and Cost/Answer rather than arbitrary weighted scalarizations.
