import {
  SystemCapabilities,
  LiveResources,
  ModelSpec,
  FrameworkSpec,
  FrameworkComparisonRecord,
  ParetoPoint,
  ExperimentSummary,
  RunRecord,
} from '../types';

const API_BASE = '/api';

export const api = {
  async getHealth(): Promise<{ status: string }> {
    const res = await fetch(`${API_BASE}/health`);
    return res.json();
  },

  async getCapabilities(): Promise<SystemCapabilities> {
    const res = await fetch(`${API_BASE}/system/capabilities`);
    return res.json();
  },

  async getLiveResources(): Promise<LiveResources> {
    const res = await fetch(`${API_BASE}/system/resources`);
    return res.json();
  },

  async getModels(): Promise<ModelSpec[]> {
    const res = await fetch(`${API_BASE}/registries/models`);
    return res.json();
  },

  async getFrameworks(): Promise<FrameworkSpec[]> {
    const res = await fetch(`${API_BASE}/registries/frameworks`);
    return res.json();
  },

  async getExperiments(): Promise<ExperimentSummary[]> {
    const res = await fetch(`${API_BASE}/experiments`);
    return res.json();
  },

  async validateExperiment(config: any): Promise<any> {
    const res = await fetch(`${API_BASE}/experiments/validate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    return res.json();
  },

  async executeRun(config: any): Promise<{ status: string; experiment_id: string }> {
    const res = await fetch(`${API_BASE}/runs/execute`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    return res.json();
  },

  async cancelRun(experimentId: string): Promise<any> {
    const res = await fetch(`${API_BASE}/runs/${experimentId}/cancel`, { method: 'POST' });
    return res.json();
  },

  async getComparison(experimentId = 'exp_pilot'): Promise<FrameworkComparisonRecord[]> {
    const res = await fetch(`${API_BASE}/results/comparison?experiment_id=${experimentId}`);
    return res.json();
  },

  async getParetoFrontier(constraints: any = {}): Promise<ParetoPoint[]> {
    const res = await fetch(`${API_BASE}/results/pareto`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(constraints),
    });
    return res.json();
  },

  // --- Dynamic Live Analytics Methods ---

  async getOverviewAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/overview`);
    return res.json();
  },

  async getFrameworkAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/frameworks`);
    return res.json();
  },

  async getModelAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/models`);
    return res.json();
  },

  async getRetrievalAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/retrieval`);
    return res.json();
  },

  async getLatencyThroughputAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/latency-throughput`);
    return res.json();
  },

  async getEnergyAnalytics(gridRegion = 'india', pue = 1.2): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/energy?grid_region=${gridRegion}&pue=${pue}`);
    return res.json();
  },

  async getAgenticAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/agentic`);
    return res.json();
  },

  async getTraceAnalytics(runId?: string): Promise<any> {
    const url = runId ? `${API_BASE}/analytics/traces?run_id=${runId}` : `${API_BASE}/analytics/traces`;
    const res = await fetch(url);
    return res.json();
  },

  async getStatisticalAnalytics(): Promise<any> {
    const res = await fetch(`${API_BASE}/analytics/statistics`);
    return res.json();
  },

  async getRunsHistory(limit = 50, offset = 0, framework?: string, status?: string): Promise<any> {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
    if (framework) params.append('framework', framework);
    if (status) params.append('status', status);
    const res = await fetch(`${API_BASE}/runs/history?${params.toString()}`);
    return res.json();
  },
};
