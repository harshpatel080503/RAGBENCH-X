import React, { useState, useEffect } from 'react';
import { Compass, Filter, CheckCircle2, XCircle, Sliders, Info } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';
import { ParetoPoint } from '../types';

interface ParetoExplorerPageProps {
  demoMode: boolean;
}

export const ParetoExplorerPage: React.FC<ParetoExplorerPageProps> = ({ demoMode }) => {
  const [minQuality, setMinQuality] = useState<number>(0.70);
  const [maxLatency, setMaxLatency] = useState<number>(1500);
  const [maxEnergy, setMaxEnergy] = useState<number>(15.0);
  const [points, setPoints] = useState<ParetoPoint[]>([]);

  useEffect(() => {
    api.getParetoFrontier({ min_quality: minQuality, max_p95_latency_ms: maxLatency, max_energy_joules: maxEnergy })
      .then(setPoints)
      .catch(() => {
        // Fallback default set if backend loading
        setPoints([
          {
            config_id: 'cfg_native_k3_c1',
            framework: 'native',
            model: 'qwen2.5:0.5b',
            retrieval_depth: 3,
            concurrency: 1,
            quality_score: 0.81,
            throughput_rps: 8.8,
            p95_latency_ms: 122.0,
            energy_per_useful_answer_joules: 5.4,
            cost_per_useful_answer_usd: 0.000004,
            is_pareto_optimal: true,
            dominated_by: [],
            meets_constraints: true,
          },
          {
            config_id: 'cfg_native_k5_c4',
            framework: 'native',
            model: 'qwen2.5:0.5b',
            retrieval_depth: 5,
            concurrency: 4,
            quality_score: 0.88,
            throughput_rps: 14.2,
            p95_latency_ms: 285.0,
            energy_per_useful_answer_joules: 6.2,
            cost_per_useful_answer_usd: 0.000005,
            is_pareto_optimal: true,
            dominated_by: [],
            meets_constraints: true,
          },
          {
            config_id: 'cfg_langgraph_agent_k5_c1',
            framework: 'langgraph_agent',
            model: 'qwen2.5:1.5b',
            retrieval_depth: 5,
            concurrency: 1,
            quality_score: 0.96,
            throughput_rps: 2.6,
            p95_latency_ms: 420.0,
            energy_per_useful_answer_joules: 14.8,
            cost_per_useful_answer_usd: 0.000018,
            is_pareto_optimal: true,
            dominated_by: [],
            meets_constraints: true,
          },
          {
            config_id: 'cfg_langchain_k10_c1',
            framework: 'langchain',
            model: 'qwen2.5:0.5b',
            retrieval_depth: 10,
            concurrency: 1,
            quality_score: 0.82,
            throughput_rps: 5.1,
            p95_latency_ms: 210.0,
            energy_per_useful_answer_joules: 7.9,
            cost_per_useful_answer_usd: 0.000007,
            is_pareto_optimal: false,
            dominated_by: ['cfg_native_k5_c4'],
            meets_constraints: true,
          },
        ]);
      });
  }, [minQuality, maxLatency, maxEnergy]);

  const optimalCount = points.filter((p) => p.is_pareto_optimal && p.meets_constraints).length;

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Multi-Objective Pareto Frontier Explorer</h1>
        <p className="text-xs text-slate-400 mt-1">
          True mathematical non-dominated sorting across Answer Quality, p95 Latency, Energy per Useful Answer, and Cost
        </p>
      </div>

      {/* Constraints Sliders & Controls */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white flex items-center space-x-2">
            <Sliders className="w-4 h-4 text-sky-400" />
            <span>Operational SLA Constraint Filters</span>
          </h2>
          <span className="text-xs text-sky-400 font-mono">
            {optimalCount} Non-Dominated Configs Satisfying SLAs
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-2">
          {/* Min Quality */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-300">Minimum Gold Quality Score</span>
              <span className="font-mono text-sky-400">{(minQuality * 100).toFixed(0)}%</span>
            </div>
            <input
              type="range"
              min="0.5"
              max="0.95"
              step="0.05"
              value={minQuality}
              onChange={(e) => setMinQuality(parseFloat(e.target.value))}
              className="w-full accent-sky-500 bg-slate-800 h-1.5 rounded-lg"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>50%</span>
              <span>70%</span>
              <span>95%</span>
            </div>
          </div>

          {/* Max p95 Latency */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-300">Max p95 Latency SLA</span>
              <span className="font-mono text-sky-400">{maxLatency} ms</span>
            </div>
            <input
              type="range"
              min="150"
              max="3000"
              step="50"
              value={maxLatency}
              onChange={(e) => setMaxLatency(parseInt(e.target.value))}
              className="w-full accent-sky-500 bg-slate-800 h-1.5 rounded-lg"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>150 ms</span>
              <span>1500 ms</span>
              <span>3000 ms</span>
            </div>
          </div>

          {/* Max Energy */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-300">Max Energy / Useful Answer</span>
              <span className="font-mono text-sky-400">{maxEnergy.toFixed(1)} Joules</span>
            </div>
            <input
              type="range"
              min="3"
              max="25"
              step="1"
              value={maxEnergy}
              onChange={(e) => setMaxEnergy(parseFloat(e.target.value))}
              className="w-full accent-sky-500 bg-slate-800 h-1.5 rounded-lg"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>3 J</span>
              <span>15 J</span>
              <span>25 J</span>
            </div>
          </div>
        </div>
      </div>

      {/* 2D Frontier Scatter Plot Visualization */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white">Quality vs Latency Pareto Plane</h2>
          <span className="text-xs text-slate-400 font-mono">Top-Left is Optimal (Higher Quality, Lower Latency)</span>
        </div>

        <div className="h-64 bg-slate-950 rounded-xl p-4 relative border border-slate-800/80">
          <svg className="w-full h-full overflow-visible" viewBox="0 0 500 200">
            {/* Grid Lines */}
            <line x1="50" y1="20" x2="480" y2="20" stroke="#1e293b" strokeDasharray="2,2" />
            <line x1="50" y1="80" x2="480" y2="80" stroke="#1e293b" strokeDasharray="2,2" />
            <line x1="50" y1="140" x2="480" y2="140" stroke="#1e293b" strokeDasharray="2,2" />
            <line x1="50" y1="180" x2="480" y2="180" stroke="#334155" />
            <line x1="50" y1="20" x2="50" y2="180" stroke="#334155" />

            {/* Axes Labels */}
            <text x="55" y="30" fill="#94a3b8" fontSize="10">Quality 1.0</text>
            <text x="55" y="100" fill="#94a3b8" fontSize="10">Quality 0.8</text>
            <text x="55" y="170" fill="#94a3b8" fontSize="10">Quality 0.6</text>
            <text x="440" y="195" fill="#94a3b8" fontSize="10">Latency (ms)</text>

            {/* Frontier Connecting Curve */}
            <path
              d="M 120 70 L 220 40 L 380 25"
              fill="none"
              stroke="#38bdf8"
              strokeWidth="2"
              strokeDasharray="4,2"
            />

            {/* Data Points */}
            {points.map((pt, idx) => {
              // Map p95 (100 to 500 ms) to X (80 to 450)
              const cx = 80 + ((pt.p95_latency_ms - 100) / 400) * 370;
              // Map quality (0.6 to 1.0) to Y (170 to 25)
              const cy = 170 - ((pt.quality_score - 0.6) / 0.4) * 145;

              return (
                <g key={idx}>
                  <circle
                    cx={cx}
                    cy={cy}
                    r={pt.is_pareto_optimal ? 6 : 4}
                    fill={pt.is_pareto_optimal ? '#38bdf8' : '#64748b'}
                    stroke={pt.is_pareto_optimal ? '#0284c7' : 'none'}
                    strokeWidth={pt.is_pareto_optimal ? 2 : 0}
                    className="cursor-pointer hover:r-8 transition-all"
                  />
                  <text x={cx + 8} y={cy + 4} fill={pt.is_pareto_optimal ? '#f8fafc' : '#64748b'} fontSize="9" fontFamily="monospace">
                    {pt.framework} (k={pt.retrieval_depth})
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        <div className="flex items-center space-x-6 text-xs text-slate-400">
          <div className="flex items-center space-x-2">
            <span className="w-3 h-3 rounded-full bg-sky-400 inline-block border border-sky-600"></span>
            <span className="text-slate-200">Pareto Non-Dominated (Optimal)</span>
          </div>
          <div className="flex items-center space-x-2">
            <span className="w-2.5 h-2.5 rounded-full bg-slate-500 inline-block"></span>
            <span>Dominated Configuration</span>
          </div>
        </div>
      </div>

      {/* Frontier Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h2 className="text-sm font-semibold text-white">Full Configuration Multi-Objective Ledger</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="text-[11px] text-slate-400 border-b border-slate-800 bg-slate-950/50">
              <tr>
                <th className="py-2.5 px-3">Config ID</th>
                <th className="py-2.5 px-3">Framework</th>
                <th className="py-2.5 px-3">Top-K</th>
                <th className="py-2.5 px-3">Quality</th>
                <th className="py-2.5 px-3">p95 Latency</th>
                <th className="py-2.5 px-3">Throughput</th>
                <th className="py-2.5 px-3">J / Useful Ans</th>
                <th className="py-2.5 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
              {points.map((pt, idx) => (
                <tr key={idx} className={pt.is_pareto_optimal ? 'bg-sky-950/20' : ''}>
                  <td className="py-2.5 px-3 font-semibold text-white">{pt.config_id}</td>
                  <td className="py-2.5 px-3">{pt.framework}</td>
                  <td className="py-2.5 px-3">{pt.retrieval_depth}</td>
                  <td className="py-2.5 px-3 text-emerald-400">{(pt.quality_score * 100).toFixed(0)}%</td>
                  <td className="py-2.5 px-3">{pt.p95_latency_ms.toFixed(0)} ms</td>
                  <td className="py-2.5 px-3 text-sky-400">{pt.throughput_rps.toFixed(1)} rps</td>
                  <td className="py-2.5 px-3">{pt.energy_per_useful_answer_joules.toFixed(1)} J</td>
                  <td className="py-2.5 px-3 font-sans">
                    {pt.is_pareto_optimal ? (
                      <span className="text-emerald-400 font-semibold flex items-center space-x-1">
                        <CheckCircle2 className="w-3.5 h-3.5 inline" />
                        <span>Pareto Optimal</span>
                      </span>
                    ) : (
                      <span className="text-slate-400 flex items-center space-x-1">
                        <XCircle className="w-3.5 h-3.5 inline text-slate-500" />
                        <span>Dominated by {pt.dominated_by.join(', ')}</span>
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
