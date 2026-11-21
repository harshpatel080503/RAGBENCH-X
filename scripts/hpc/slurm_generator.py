"""
RAGBench-X: Sheshnag HPC Slurm Batch Script Generator
Generates reproducible Slurm jobs for Profile C datacenter GPU execution (Prompt §22).
"""

from __future__ import annotations
from pathlib import Path
from typing import Optional


class SlurmGenerator:
    """Generates portable Slurm sbatch job submission scripts for Sheshnag cluster."""

    @classmethod
    def generate_sbatch_script(
        cls,
        experiment_id: str,
        job_name: str = "ragbench_x",
        partition: str = "gpu",
        num_gpus: int = 1,
        gpu_type: str = "a100",
        cpus_per_task: int = 8,
        memory_gb: int = 64,
        time_limit: str = "04:00:00",
        output_dir: str | Path = "scripts/hpc",
    ) -> Path:
        """Constructs an sbatch submission script with environment locks and DCGM telemetry."""
        path = Path(output_dir)
        path.mkdir(parents=True, exist_ok=True)
        script_file = path / f"submit_{experiment_id}.sh"

        script_content = f"""#!/bin/bash
# ==============================================================================
# RAGBench-X: Sheshnag HPC Batch Experiment Submission
# Experiment: {experiment_id}
# ==============================================================================
#SBATCH --job-name={job_name}
#SBATCH --partition={partition}
#SBATCH --gres=gpu:{gpu_type}:{num_gpus}
#SBATCH --cpus-per-task={cpus_per_task}
#SBATCH --mem={memory_gb}G
#SBATCH --time={time_limit}
#SBATCH --output=logs/slurm_{experiment_id}_%j.out
#SBATCH --error=logs/slurm_{experiment_id}_%j.err

echo "=== RAGBench-X HPC Execution Commenced ==="
echo "Node: $(hostname)"
echo "Date: $(date)"
echo "CUDA Devices: $CUDA_VISIBLE_DEVICES"

# Module loading
module purge
module load cuda/12.2
module load python/3.11

# Activate virtual environment
source /home/$USER/venvs/ragbench/bin/activate

# Start background DCGM profiling if available
if command -v dcgmi &> /dev/null; then
    echo "Starting NVIDIA DCGM telemetry..."
    dcgmi profile --pause &
fi

# Run benchmark matrix
python -m benchmark.controller.execution.runner --config configs/experiments/{experiment_id}.yaml

echo "=== RAGBench-X HPC Execution Finished ==="
date
"""
        with open(script_file, "w", encoding="utf-8", newline="\n") as f:
            f.write(script_content)

        return script_file
