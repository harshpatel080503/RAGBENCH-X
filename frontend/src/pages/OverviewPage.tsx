import React from 'react';
import { Activity, Box, CheckCircle2, Cpu, FlaskConical, Gauge, GitCompare, Layers, Zap } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';

interface OverviewPageProps {
  demoMode: boolean;
  onNavigate: (page: string) => void;
}

export const OverviewPage: React.FC<OverviewPageProps> = ({ demoMode, onNavigate }) => {
  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Platform Overview</h1>
          <p className="text-xs text-slate-400 mt-1">
            End-to-End ML Systems Engineering, RAG & Agentic AI Benchmarking Infrastructure
          </p>
        </div>

        <button
          onClick={() => onNavigate('builder')}
          className="bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold px-4 py-2 rounded-lg flex items-center space-x-2 shadow-lg shadow-sky-600/20 transition-colors"
        >
          <FlaskConical className="w-4 h-4" />
          <span>Configure Experiment</span>
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Total Evaluated Requests"
          value="1,420"
          icon={Activity}
          delta="+340 today"
          deltaType="positive"
          subtitle="4 frozen datasets"
        />
        <MetricCard
          title="Min Orchestration Latency"
          value="0.22"
          unit="ms"
          icon={Gauge}
          delta="Native Python"
          deltaType="positive"
          subtitle="Theoretical lower bound"
        />
        <MetricCard
          title="Best Quality / Joule"
          value="0.061"
          unit="score/J"
          icon={Zap}
          delta="Qwen2.5-0.5B (k=1)"
          deltaType="positive"
          subtitle="Pareto-efficient edge"
        />
        <MetricCard
          title="Monitored GPU Power"
          value="24.8"
          unit="W"
          icon={Cpu}
          delta="GTX 1650 Ti"
          deltaType="neutral"
          subtitle="NVML 1Hz telemetry"
        />
      </div>

      {/* Quick Launch & Experiment Tracks */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center space-x-2.5">
            <div className="w-7 h-7 rounded-lg bg-sky-950 border border-sky-800 flex items-center justify-center text-sky-400">
              <GitCompare className="w-4 h-4" />
            </div>
            <h2 className="text-sm font-semibold text-white">Track A: Standard RAG</h2>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Compares Native Python, LangChain, LlamaIndex, and LangGraph pipelines under bit-for-bit identical retrieval, prompts, and decoding controls to isolate abstraction overhead.
          </p>
          <button
            onClick={() => onNavigate('frameworks')}
            className="w-full bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs py-2 rounded-lg font-medium transition-colors border border-slate-700"
          >
            View Framework Benchmark
          </button>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center space-x-2.5">
            <div className="w-7 h-7 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Box className="w-4 h-4" />
            </div>
            <h2 className="text-sm font-semibold text-white">Track B: Agentic AI</h2>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Quantifies the marginal systems tax of multi-step autonomous planning, tool routing, and verification compared with single-turn standard RAG.
          </p>
          <button
            onClick={() => onNavigate('agentic')}
            className="w-full bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs py-2 rounded-lg font-medium transition-colors border border-slate-700"
          >
            Inspect Agentic Traces
          </button>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center space-x-2.5">
            <div className="w-7 h-7 rounded-lg bg-emerald-950 border border-emerald-800 flex items-center justify-center text-emerald-400">
              <Zap className="w-4 h-4" />
            </div>
            <h2 className="text-sm font-semibold text-white">Multi-Objective Pareto</h2>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Calculates non-dominated trade-off frontiers across Quality, Throughput, p95 Latency, Energy/Answer, and Dollar Cost under deployment SLO constraints.
          </p>
          <button
            onClick={() => onNavigate('pareto')}
            className="w-full bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs py-2 rounded-lg font-medium transition-colors border border-slate-700"
          >
            Explore Pareto Frontier
          </button>
        </div>
      </div>

      {/* Recent Benchmark Matrix Summary */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <h3 className="text-sm font-semibold text-white mb-3">Audited Benchmark Status</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="pb-2.5 font-medium">Subsystem</th>
                <th className="pb-2.5 font-medium">Hardware Profile</th>
                <th className="pb-2.5 font-medium">Evaluated Models</th>
                <th className="pb-2.5 font-medium">Telemetry Scope</th>
                <th className="pb-2.5 font-medium">Verification Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              <tr>
                <td className="py-2.5 font-medium text-white">Track A: Native Baseline</td>
                <td className="py-2.5 text-sky-400">Profile B (GTX 1650 Ti)</td>
                <td className="py-2.5">Qwen2.5-0.5B, 1.5B</td>
                <td className="py-2.5">Monotonic Spans + NVML</td>
                <td className="py-2.5"><span className="text-emerald-400 font-medium">TESTED & AUDITED</span></td>
              </tr>
              <tr>
                <td className="py-2.5 font-medium text-white">Track A: LangChain LCEL</td>
                <td className="py-2.5 text-sky-400">Profile B (GTX 1650 Ti)</td>
                <td className="py-2.5">Qwen2.5-0.5B, 1.5B</td>
                <td className="py-2.5">Monotonic Spans + NVML</td>
                <td className="py-2.5"><span className="text-emerald-400 font-medium">TESTED & AUDITED</span></td>
              </tr>
              <tr>
                <td className="py-2.5 font-medium text-white">Track B: LangGraph Research Agent</td>
                <td className="py-2.5 text-sky-400">Profile B (GTX 1650 Ti)</td>
                <td className="py-2.5">Qwen2.5-1.5B</td>
                <td className="py-2.5">Tool Traces + Tokens + Joules</td>
                <td className="py-2.5"><span className="text-emerald-400 font-medium">TESTED & AUDITED</span></td>
              </tr>
              <tr>
                <td className="py-2.5 font-medium text-white">Profile C: Sheshnag Cluster Slurm</td>
                <td className="py-2.5 text-indigo-400">Profile C (A100 / H100)</td>
                <td className="py-2.5">7B, 14B, 70B Tiers</td>
                <td className="py-2.5">NVIDIA DCGM + Slurm Batch</td>
                <td className="py-2.5"><span className="text-amber-400 font-medium">SCRIPT GENERATED</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
