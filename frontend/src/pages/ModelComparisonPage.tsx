import React from 'react';
import { Box, Cpu, DollarSign, Gauge, ShieldAlert } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';

interface ModelComparisonPageProps {
  demoMode: boolean;
}

export const ModelComparisonPage: React.FC<ModelComparisonPageProps> = ({ demoMode }) => {
  const modelTiers = [
    {
      tier: 'Small (Tier 1)',
      model: 'Qwen 2.5 0.5B Instruct',
      params: '0.49B',
      vram: '850 MB',
      quality: 0.74,
      latency: 65.0,
      throughput: 38.5,
      profile: 'Profile B (Local GTX 1650 Ti)',
      status: 'Fully Tested',
    },
    {
      tier: 'Small (Tier 1)',
      model: 'Qwen 2.5 1.5B Instruct',
      params: '1.54B',
      vram: '1,600 MB',
      quality: 0.88,
      latency: 118.0,
      throughput: 18.2,
      profile: 'Profile B (Local GTX 1650 Ti)',
      status: 'Fully Tested',
    },
    {
      tier: 'Medium (Tier 2)',
      model: 'Qwen 2.5 7B Instruct',
      params: '7.61B',
      vram: '5,500 MB',
      quality: 0.93,
      latency: 340.0,
      throughput: 6.8,
      profile: 'Profile C (Sheshnag HPC)',
      status: 'Slurm Ready',
    },
    {
      tier: 'Large (Tier 3)',
      model: 'GPT-OSS 20.9B MXFP4',
      params: '20.9B',
      vram: '14,000 MB',
      quality: 0.96,
      latency: 820.0,
      throughput: 2.4,
      profile: 'Profile C (Sheshnag HPC)',
      status: 'Slurm Ready',
    },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Model Tier Comparison</h1>
        <p className="text-xs text-slate-400 mt-1">
          Characterizing the quality-memory-compute trade-off across Small, Medium, and Large LLMs (Prompt §9.2)
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MetricCard
          title="Sweet Spot Quality / Compute"
          value="Qwen 1.5B"
          icon={Box}
          delta="F1: 0.88"
          deltaType="positive"
          subtitle="Fits resident in 4GB VRAM"
        />
        <MetricCard
          title="Diminishing Returns Threshold"
          value="7B Model"
          icon={Gauge}
          delta="+5.7% accuracy"
          deltaType="neutral"
          subtitle="+2.9x latency & compute"
        />
        <MetricCard
          title="HPC Profile Requirement"
          value="> 4.0 GB"
          unit="VRAM"
          icon={Cpu}
          delta="Sheshnag Cluster"
          deltaType="neutral"
          subtitle="A100 / H100 execution"
        />
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Model Checkpoint</th>
                <th className="py-3 px-4">Tier</th>
                <th className="py-3 px-4">Params</th>
                <th className="py-3 px-4">VRAM Demand</th>
                <th className="py-3 px-4">Answer Quality (F1)</th>
                <th className="py-3 px-4">Latency (p50)</th>
                <th className="py-3 px-4">Throughput</th>
                <th className="py-3 px-4">Target Profile</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {modelTiers.map((m) => (
                <tr key={m.model} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 font-mono font-medium text-white">{m.model}</td>
                  <td className="py-3 px-4 text-slate-400">{m.tier}</td>
                  <td className="py-3 px-4 font-mono">{m.params}</td>
                  <td className="py-3 px-4 font-mono text-sky-400">{m.vram}</td>
                  <td className="py-3 px-4 font-mono font-semibold text-emerald-400">{m.quality}</td>
                  <td className="py-3 px-4 font-mono">{m.latency} ms</td>
                  <td className="py-3 px-4 font-mono">{m.throughput} rps</td>
                  <td className="py-3 px-4 text-[11px] text-slate-400">{m.profile}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
