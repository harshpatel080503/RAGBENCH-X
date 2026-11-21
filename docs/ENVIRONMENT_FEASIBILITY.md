# Environment Audit & Hardware Feasibility Assessment

**Date:** 2026-11-21  
**Project:** RAGBench-X  
**Operating System:** Windows 10/11 (PowerShell environment)  

---

## 1. Hardware Architecture Audit

### 1.1 Local GPU Specifications
* **Device:** NVIDIA GeForce GTX 1650 Ti (Mobile / Desktop)
* **Architecture:** Turing (TU117 / TU106 core, Compute Capability 7.5)
* **VRAM Capacity:** 4,096 MiB (4.0 GB GDDR6)
* **Driver Version:** 560.81
* **CUDA Version (Driver):** 12.6
* **CUDA Version (PyTorch):** PyTorch 2.7.1 + cu118
* **Power Cap:** 50 Watts (Typical idle: 3W, peak: ~50W)
* **Sensor Capabilities:**
  - Power Draw (Watts): Exposing real-time wattage via `nvidia-smi` / NVML.
  - Temperature (°C): Exposed.
  - Utilization (%): SM compute utilization and Memory controller utilization exposed.
  - Clocks (MHz): Graphics clock and Memory clock exposed.
  - Hardware Energy Counters: Accumulator not exposed directly on mobile Turing; numerical trapezoidal integration over power samples ($\sum P(t)\Delta t$) is required and valid.

### 1.2 System Memory and Host CPU
* **Host OS:** Windows x86_64
* **Python Runtime:** Python 3.12.10 (located in `E:\Data Science Study\Project\venv`)
* **Host Telemetry:** `psutil` 7.1.3 functional (per-process RSS, VMS, CPU % user/system, disk I/O, context switches).
* **Analytical Store:** `duckdb` 1.5.2 functional.
* **Vector Indexing:** `faiss-cpu` 1.13.2 functional.
* **Node.js / Web:** Node.js v20+ and npm functional in `C:\Program Files\nodejs\`.

### 1.3 Local Inference Server Availability
* **Ollama Service:** Detected active and listening on `http://localhost:11434`.
* **OpenAI-Compatible Endpoint:** Verified active on `http://localhost:11434/v1/chat/completions` and `http://localhost:11434/v1/models`.
* **Currently Loaded Checkpoint:** `gpt-oss:20b` (quantized 20.9B parameter model).

---

## 2. Experimental Feasibility Assessment by Model Tier

Given the 4.0 GB VRAM limit of the GTX 1650 Ti:

| Model Tier | Parameter Range | VRAM at FP16 | VRAM at 4-bit (AWQ/GGUF) | GTX 1650 Ti Feasibility | Execution Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Small (Tier 1)** | 0.5B – 2B | ~1.0 – 4.0 GB | ~0.5 – 1.5 GB | **Fully Feasible on Local GPU** | Run locally via Ollama / Hugging Face pipeline / llama-cpp with complete GPU residency and local NVML power telemetry. Examples: `qwen2.5:0.5b`, `qwen2.5:1.5b`, `smollm2:1.7b`. |
| **Medium (Tier 2)** | 7B – 8B | ~14 – 16 GB | ~4.5 – 5.5 GB | **Marginal / Partial Offload** | Exceeds 4GB VRAM; runs via CPU offloading or quantized Ollama execution with shared RAM. Real GPU telemetry covers only offloaded layers. Primary execution path: Sheshnag HPC (Slurm). |
| **Large (Tier 3)** | 14B – 20B+ | ~28 – 40+ GB | ~10 – 14 GB | **Infeasible on Local GPU VRAM** | Runs on local Ollama via RAM paging (high latency) or on Sheshnag A100/H100 GPUs. Must be benchmarked on Sheshnag cluster or marked as Profile C. |

---

## 3. Execution Profiles

To prevent scientific dishonesty and ensure seamless development across varying environments, RAGBench-X defines three distinct Execution Profiles:

```mermaid
flowchart TD
    subgraph ProfileA ["Profile A: Local Dev & Mock / Micro"]
        A1["CPU / 4GB GPU Fixture Runs"]
        A2["Synthetic Test Datasets"]
        A3["Unit & Contract Tests"]
        A4["End-to-End Dashboard Validation"]
    end
    
    subgraph ProfileB ["Profile B: Local GPU Pilot"]
        B1["GTX 1650 Ti (4GB)"]
        B2["Small Models: Qwen2.5-0.5B / 1.5B"]
        B3["Real NVML / nvidia-smi Telemetry"]
        B4["HotpotQA Pilot Corpus"]
    end
    
    subgraph ProfileC ["Profile C: Sheshnag HPC Cluster"]
        C1["Slurm Batch Jobs"]
        C2["A100 / H100 Datacenter GPUs"]
        C3["Medium & Large Models (7B, 14B, 70B)"]
        C4["NVIDIA DCGM High-Frequency Telemetry"]
        C5["Massive Concurrency (16, 32, 64, 128)"]
    end
```

### Profile A — Local Development, Validation & Mock
* **Purpose:** Software engineering, UI development, API testing, contract testing, and CI verification.
* **Inference:** Fast local mock engine / deterministic fixture server, or local Ollama with tiny contexts.
* **Telemetry:** Real psutil host telemetry + synthetic/simulated GPU power when GPU is idle.

### Profile B — Local GPU Pilot & Screening
* **Purpose:** Real hardware validation on the available NVIDIA GTX 1650 Ti.
* **Inference:** Local Ollama / Hugging Face serving Small tier models (`qwen2.5:0.5b`, `qwen2.5:1.5b`) with full VRAM residency.
* **Telemetry:** Real NVML power, temperature, and utilization sampling at 1 Hz; real host metrics.

### Profile C — Sheshnag HPC / Datacenter Cluster
* **Purpose:** High-capacity confirmatory experiments, medium/large model tiers, and high concurrency sweeps.
* **Execution:** Automated Slurm batch job generator scripts (`sbatch`), recording node metadata, DCGM profiles, and synchronizing Parquet experiment artifacts back to the workspace.
