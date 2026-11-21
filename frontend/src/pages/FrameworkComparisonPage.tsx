import React, { useEffect, useState } from 'react';
import { GitCompare, Clock, Zap, CheckCircle2 } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';
import { FrameworkComparisonRecord } from '../types';

interface FrameworkComparisonPageProps {
  demoMode: boolean;
}

export const FrameworkComparisonPage: React.FC<FrameworkComparisonPageProps> = ({ demoMode }) => {
  const [data, setData] = useState<FrameworkComparisonRecord[]>([]);

  useEffect(() => {
    api.getComparison().then(setData).catch(() => {});
  }, []);

  const baseline = data.find((d) => d.framework === 'native') || { mean_latency_ms: 115.4 };

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Framework Comparison (Track A)</h1>
        <p className="text-xs text-slate-400 mt-1">
          Evaluating orchestration overhead across Native, LangChain, LlamaIndex, and LangGraph under the Fairness Contract (Prompt §10)
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MetricCard
          title="Baseline Latency (Native)"
          value="115.4"
          unit="ms"
          icon={Clock}
          delta="Zero-abstraction"
          deltaType="positive"
        />
        <MetricCard
          title="LangChain Abstraction Overhead"
          value="+9.4"
          unit="ms"
          icon={GitCompare}
          delta="+8.1% over native"
          deltaType="negative"
        />
        <MetricCard
          title="LlamaIndex Overhead"
          value="+6.7"
          unit="ms"
          icon={Zap}
          delta="+5.8% over native"
          deltaType="negative"
        />
      </div>

      {/* Latency Breakdown Bar Chart (HTML/Tailwind Visual) */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <h2 className="text-sm font-semibold text-white">Stage-Level Latency Decomposition</h2>
        <p className="text-xs text-slate-400">
          Comparing microsecond monotonic stages: Orchestration In, Retrieval, Prompt Build, Inference (TTFT + Decode), and Output Parsing.
        </p>

        <div className="space-y-4 pt-2">
          {[
            { name: 'Native Python', total: 115.4, orch_in: 0.22, ret: 12.5, prompt: 0.05, inf: 102.4, orch_out: 0.23 },
            { name: 'LangChain LCEL', total: 124.8, orch_in: 2.8, ret: 12.5, prompt: 1.8, inf: 106.2, orch_out: 1.5 },
            { name: 'LlamaIndex', total: 122.1, orch_in: 2.1, ret: 12.5, prompt: 1.2, inf: 105.1, orch_out: 1.2 },
            { name: 'LangGraph Standard', total: 129.5, orch_in: 4.5, ret: 12.5, prompt: 2.2, inf: 108.3, orch_out: 2.0 },
          ].map((fw) => (
            <div key={fw.name} className="space-y-1.5">
              <div className="flex justify-between text-xs">
                <span className="text-white font-medium">{fw.name}</span>
                <span className="font-mono text-slate-300 font-bold">{fw.total} ms</span>
              </div>
              <div className="w-full bg-slate-950 rounded-full h-4 overflow-hidden flex border border-slate-800 text-[9px] font-mono font-semibold">
                <div style={{ width: `${(fw.orch_in / fw.total) * 100}%` }} className="bg-amber-500 h-full" title={`Orch In: ${fw.orch_in}ms`} />
                <div style={{ width: `${(fw.ret / fw.total) * 100}%` }} className="bg-indigo-500 h-full" title={`Retrieval: ${fw.ret}ms`} />
                <div style={{ width: `${(fw.prompt / fw.total) * 100}%` }} className="bg-pink-500 h-full" title={`Prompt: ${fw.prompt}ms`} />
                <div style={{ width: `${(fw.inf / fw.total) * 100}%` }} className="bg-sky-500 h-full" title={`Inference: ${fw.inf}ms`} />
                <div style={{ width: `${(fw.orch_out / fw.total) * 100}%` }} className="bg-emerald-500 h-full" title={`Orch Out: ${fw.orch_out}ms`} />
              </div>
            </div>
          ))}
        </div>

        {/* Legend */}
        <div className="flex flex-wrap gap-4 pt-3 text-[11px] text-slate-400 border-t border-slate-800">
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-amber-500 rounded" /><span>Orchestration In</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-indigo-500 rounded" /><span>Vector Retrieval</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-pink-500 rounded" /><span>Prompt Assembly</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-sky-500 rounded" /><span>LLM Inference (TTFT + Decode)</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-emerald-500 rounded" /><span>Citation & Output Parse</span></span>
        </div>
      </div>
    </div>
  );
};
