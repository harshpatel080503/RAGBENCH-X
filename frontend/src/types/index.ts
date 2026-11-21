export interface SystemCapabilities {
  platform: string;
  python_version: string;
  accelerator: {
    device_name: string;
    vram_total_mb: number;
    vram_used_mb: number;
    power_watts: number;
    measurement_source: string;
  };
  host: {
    cpu_cores: number;
    ram_total_mb: number;
    ram_used_mb: number;
  };
  active_profiles: string[];
}

export interface LiveResources {
  timestamp: number;
  cpu_percent: number;
  ram_percent: number;
  gpu_util_percent: number;
  vram_used_mb: number;
  power_watts: number;
  temperature_c: number;
}

export interface ModelSpec {
  model_id: string;
  display_name: string;
  family: string;
  tier: string;
  parameter_count_b: number;
  quantization: string;
  context_window_tokens: number;
  vram_required_mb: number;
  supported_profile: string;
  recommended_serving_engine: string;
}

export interface FrameworkSpec {
  id: string;
  name: string;
  track: string;
  overhead_baseline: boolean;
}

export interface FrameworkComparisonRecord {
  framework: string;
  requests_evaluated: number;
  mean_latency_ms: number;
  p95_latency_ms: number;
  avg_input_tokens: number;
  avg_output_tokens: number;
}

export interface ParetoPoint {
  config_id: string;
  framework: string;
  model: string;
  retrieval_depth: number;
  concurrency: number;
  quality_score: number;
  throughput_rps: number;
  p95_latency_ms: number;
  energy_per_useful_answer_joules: number;
  cost_per_useful_answer_usd: number;
  is_pareto_optimal: boolean;
  dominated_by: string[];
  meets_constraints: boolean;
  rejection_reason?: string;
}

export interface ExperimentSummary {
  experiment_id: string;
  name: string;
  track: string;
  description: string;
  created_at: number;
}

export interface RunRecord {
  run_id: string;
  experiment_id: string;
  framework: string;
  model: string;
  dataset: string;
  retrieval_depth: number;
  concurrency: number;
  repetition_index: number;
  status: string;
  total_requests: number;
  completed_requests: number;
  failed_requests: number;
}
