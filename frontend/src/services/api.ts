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
};
