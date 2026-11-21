# RAGBench-X: Risks, Limitations & Threats to Validity

**Course:** DS635 — Machine Learning System Engineering  
**Project:** RAGBench-X — Large-Scale Systems Benchmark for RAG and Agentic AI  

---

## 1. Identified Engineering & Scientific Risks

### 1.1 Combinatorial Explosion of the Experimental Matrix
* **Risk:** A full factorial sweep across 4 Frameworks $\times$ 3 Model Tiers $\times$ 5 Retrieval Depths ($k=1,3,5,10,20$) $\times$ 5 Concurrency Levels ($1,4,16,32,64$) $\times$ 3 Repetitions yields 900 distinct benchmark runs. At 5 minutes per run, this would require 75 GPU-hours, risking schedule exhaustion and compute quota limits.
* **Mitigation:**
  - Implement a **Pre-Flight Workload Estimator** that calculates estimated runtime and token consumption before job submission.
  - Employ a **Staged Experimental Methodology**:
    1. *Smoke Tests:* 1–2 queries per cell to verify interface validity.
    2. *Fractional Factorial Screening:* Identify non-viable cells (e.g., concurrency 64 on 4GB GPU crashing with OOM) and prune them.
    3. *Confirmatory Repetitions:* Execute 3+ repetitions with randomized order only on viable, informative cells.

### 1.2 Thermal Drift and Accelerator State Confounding
* **Risk:** Running heavy GPU workloads consecutively causes GPU junction temperature to rise from 45°C to 75°C, triggering dynamic clock throttling (e.g., core clock dropping from 1785 MHz to 1500 MHz). This would artificially inflate the measured latency of experiments executed later in the sequence.
* **Mitigation:**
  - Enforce automated **Cool-Down Windows** between intensive runs until GPU temperature drops below 55°C.
  - Employ **Randomized Block Scheduling**: Shuffle the execution order of framework configurations within each test block rather than executing all LangChain runs followed by all Native runs.
  - Continuously log GPU junction temperature and graphics clock frequency in the telemetry stream to identify and control for thermal throttling post-hoc.

### 1.3 Asymmetric Framework Features & Prompt Injection
* **Risk:** Frameworks like LangChain or LlamaIndex often introduce default system prompts, hidden few-shot examples, or automatic memory managers that alter the exact prompt delivered to the LLM, confounding orchestration latency with prompt length differences.
* **Mitigation:**
  - Build automated **Contract Verification Tests** (`tests/contract/test_fairness_contract.py`) that intercept outgoing LLM requests from all adapters and assert exact character-level equivalence of prompt templates, system instructions, and decoding parameters.

### 1.4 Windows Platform & Hardware Sensor Constraints
* **Risk:** Datacenter tools such as NVIDIA DCGM (Data Center GPU Manager) and vLLM have native Linux dependencies and may be restricted on Windows.
* **Mitigation:**
  - Use NVML / `nvidia-smi` high-frequency sampling for power, clock, and VRAM monitoring on Windows.
  - Support Ollama and `llama-cpp-python` as primary local serving engines on Windows.
  - Provide Slurm submission scripts (`scripts/hpc/`) for full DCGM and vLLM execution on Linux-based HPC clusters (Sheshnag).

---

## 2. Threats to Scientific Validity

| Threat Type | Specific Vulnerability | System Safeguard |
| :--- | :--- | :--- |
| **Internal Validity** | Frameworks using different chunking or retrieval algorithms. | Shared FAISS vector index and shared chunker enforce identical retrieved passages. |
| **Construct Validity** | Equating end-to-end latency with framework overhead. | Fixed-Evidence Replay Mode separates orchestration overhead ($\tau_{\text{adapter}}$) from retrieval variance. |
| **Statistical Validity** | Non-normal latency distributions evaluated with Student's t-test. | Non-parametric bootstrap confidence intervals and Wilcoxon signed-rank tests with Holm-Bonferroni correction. |
| **External Validity** | Over-generalizing findings from a single model family or GPU. | Explicitly conditioning all conclusions on hardware profile, model family, and pinning version manifests. |
| **Ecological Validity** | Testing only single-user, sequential requests. | Benchmarking under multi-tenant closed-loop concurrency and Poisson open-loop arrival rates. |
