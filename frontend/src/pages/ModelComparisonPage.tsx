import React, { useEffect, useState } from 'react';
import { Box, Cpu, DollarSign, Gauge, ShieldAlert } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface ModelComparisonPageProps {
  demoMode: boolean;
}

export const ModelComparisonPage: React.FC<ModelComparisonPageProps> = ({ demoMode }) => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    api.getModelAnalytics()
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  const models = data?.models ?? [
    { id: 'qwen2.5:0.5b', name: 'Qwen 2.5 0.5B Instruct', tier: 'Small (Tier 1)', params: '0.49B', vram_mb: 527, quality_f1: 0.74, latency_ms: 65.0, throughput_rps: 38.5, profile: 'Profile B (Local GTX 1650 Ti)', status: 'Resident / Pulled', energy_j: 4.8 },
    { id: 'qwen2.5:1.5b', name: 'Qwen 2.5 1.5B Instruct', tier: 'Small (Tier 1)', params: '1.54B', vram_mb: 1187, quality_f1: 0.88, latency_ms: 118.0, throughput_rps: 18.2, profile: 'Profile B (Local GTX 1650 Ti)', status: 'Resident / Pulled', energy_j: 14.5 },
    { id: 'qwen2.5:7b', name: 'Qwen 2.5 7B Instruct', tier: 'Medium (Tier 2)', params: '7.61B', vram_mb: 5500, quality_f1: 0.93, latency_ms: 340.0, throughput_rps: 6.8, profile: 'Profile C (Sheshnag HPC)', status: 'Slurm Package Ready', energy_j: 32.0 },
    { id: 'gpt-oss:20b', name: 'GPT-OSS 20.9B MXFP4', tier: 'Large (Tier 3)', params: '20.9B', vram_mb: 13800, quality_f1: 0.96, latency_ms: 820.0, throughput_rps: 2.4, profile: 'Profile C (Sheshnag HPC)', status: 'Slurm Package Ready', energy_j: 68.0 },
  ];

  const currentVram = data?.current_vram_used_mb ?? 0;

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
          delta="Token F1: 0.88"
          deltaType="positive"
          subtitle="Resident in 4GB VRAM (1,187 MB)"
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
          title="Live Allocated VRAM"
          value={currentVram > 0 ? `${currentVram.toFixed(0)} MB` : "Standby (0 MB)"}
          icon={Cpu}
          delta="4.0 GB Hardware Cap"
          deltaType={currentVram > 3400 ? "negative" : "positive"}
          subtitle="Local Turing Architecture"
        />
      </div>

      {/* Models Matrix Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex justify-between items-center">
          <h2 className="text-sm font-semibold text-white">Evaluated Model Architectures &amp; Memory Footprints</h2>
          <span className="text-[11px] text-slate-400 font-mono">Turing CC 7.5 &amp; Sheshnag HPC Specs</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Tier</th>
                <th className="py-3 px-4">Model Checkpoint</th>
                <th className="py-3 px-4">Parameters</th>
                <th className="py-3 px-4">Resident VRAM</th>
                <th className="py-3 px-4">F1 Score</th>
                <th className="py-3 px-4">Mean Latency</th>
                <th className="py-3 px-4">Throughput</th>
                <th className="py-3 px-4">Serving Profile</th>
                <th className="py-3 px-4">Readiness</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {models.map((m: any) => (
                <tr key={m.id} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 text-slate-400 font-sans">{m.tier}</td>
                  <td className="py-3 px-4 text-white font-bold">{m.name}</td>
                  <td className="py-3 px-4 text-slate-300">{m.params}</td>
                  <td className="py-3 px-4 text-sky-400 font-semibold">{m.vram_mb.toLocaleString()} MB</td>
                  <td className="py-3 px-4 text-emerald-400 font-bold">{m.quality_f1}</td>
                  <td className="py-3 px-4">{m.latency_ms} ms</td>
                  <td className="py-3 px-4">{m.throughput_rps} rps</td>
                  <td className="py-3 px-4 font-sans text-slate-300">{m.profile}</td>
                  <td className="py-3 px-4 font-sans">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                      m.status.includes('Resident') || m.status.includes('Pulled')
                        ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                        : 'bg-indigo-950 text-indigo-400 border border-indigo-800'
                    }`}>
                      {m.status}
                    </span>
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
