#!/bin/bash
# ==============================================================================
# RAGBench-X: Sheshnag HPC Batch Experiment Submission
# Cluster: Dhirubhai Ambani University (DAU) Sheshnag Supercomputing Facility
# Target Accelerators: NVIDIA A100-SXM4-80GB / H100-80GB
# ==============================================================================
#SBATCH --job-name=ragbench_a100
#SBATCH --partition=gpu
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/slurm_sheshnag_a100_%j.out
#SBATCH --error=logs/slurm_sheshnag_a100_%j.err

echo "=== RAGBench-X Sheshnag HPC Execution Commenced ==="
echo "Node: $(hostname)"
echo "Date: $(date)"
echo "CUDA Devices: $CUDA_VISIBLE_DEVICES"

# Load DAU Sheshnag modules
module purge
module load cuda/12.2
module load python/3.11

# Activate environment
source /home/$USER/venvs/ragbench/bin/activate

# Start NVIDIA Data Center GPU Manager (DCGM) power & energy profiling
if command -v dcgmi &> /dev/null; then
    echo "Starting NVIDIA DCGM telemetry collector (1 Hz)..."
    dcgmi profile --pause &
fi

# Run benchmark matrix sweep across Medium/Large models (7B, 14B, 70B)
python -m benchmark.controller.execution.runner --config configs/experiments/sheshnag_a100_matrix.yaml

echo "=== RAGBench-X Sheshnag HPC Execution Finished ==="
date
