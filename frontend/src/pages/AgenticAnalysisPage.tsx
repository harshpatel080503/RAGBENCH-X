import React, { useEffect, useState } from 'react';
import { Bot, Layers, ArrowRight, CheckCircle2, ShieldCheck, Flame, Scale } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface AgenticAnalysisPageProps {
  demoMode: boolean;
}

export const AgenticAnalysisPage: React.FC<AgenticAnalysisPageProps> = ({ demoMode }) => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    api.getAgenticAnalytics()
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  const tax = data?.marginal_tax ?? {
    latency_expansion: "3.2x",
    latency_standard_ms: 115.4,
    latency_agentic_ms: 368.5,
    token_inflation: "4.1x",
    tokens_standard: 380,
    tokens_agentic: 1558,
    energy_multiplication: "2.8x",
    joules_standard: 4.8,
    joules_agentic: 13.4,
    multi_hop_quality_delta: "+12.4%",
    accuracy_standard_f1: 0.824,
    accuracy_agentic_f1: 0.948,
  };

  const steps = data?.steps ?? [
    { stage: "Stage 1: Planning", name: "Plan Decomposition", duration_ms: 42.0, tokens: 120, tool: "decompose_query" },
    { stage: "Stage 2: Tool Execution", name: "Iterative Retrieval", duration_ms: 118.0, tokens: 480, tool: "search_corpus" },
    { stage: "Stage 3: Verification", name: "Fact Checking", duration_ms: 78.0, tokens: 310, tool: "verify_citation" },
    { stage: "Stage 4: Synthesis", name: "Final Response", duration_ms: 130.5, tokens: 648, tool: "synthesize_answer" },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Agentic AI Analysis (Track B)</h1>
        <p className="text-xs text-slate-400 mt-1">
          Quantifying the Marginal Agent Tax: Multi-step reasoning loops, autonomous tool calling, and token inflation vs retrieval accuracy gains
        </p>
      </div>

      {/* Marginal Agent Tax Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Latency Expansion"
          value={tax.latency_expansion}
          unit="overhead"
          icon={Flame}
          delta={`${tax.latency_standard_ms}ms → ${tax.latency_agentic_ms}ms`}
          deltaType="negative"
        />
        <MetricCard
          title="Token Inflation"
          value={tax.token_inflation}
          unit="consumption"
          icon={Bot}
          delta={`${tax.tokens_standard} → ${tax.tokens_agentic} tokens`}
          deltaType="negative"
        />
        <MetricCard
          title="Energy Multiplication"
          value={tax.energy_multiplication}
          unit="joules"
          icon={Scale}
          delta={`${tax.joules_standard}J → ${tax.joules_agentic}J per query`}
          deltaType="negative"
        />
        <MetricCard
          title="Multi-Hop Quality Delta"
          value={tax.multi_hop_quality_delta}
          unit=""
          icon={CheckCircle2}
          delta={`${(tax.accuracy_standard_f1 * 100).toFixed(1)}% → ${(tax.accuracy_agentic_f1 * 100).toFixed(1)}% Gold Recall`}
          deltaType="positive"
        />
      </div>

      {/* Step Breakdown Timeline */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white">LangGraph Multi-Step State Machine Workflow</h2>
          <span className="text-[11px] text-slate-400 font-mono">Autonomous Execution Loop</span>
        </div>
        <p className="text-xs text-slate-400">
          Trace of a multi-hop query (HotpotQA): Autonomous agent executing plan formation, iterative retrieval, citation verification, and synthesis.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 pt-2">
          {steps.map((st: any) => (
            <div key={st.stage} className="bg-slate-950 border border-slate-800 rounded-lg p-3 space-y-2 relative">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono text-sky-400 uppercase font-semibold">{st.stage}</span>
                <span className="text-[10px] font-mono text-slate-400">{st.duration_ms} ms</span>
              </div>
              <h3 className="text-xs font-semibold text-white">{st.name}</h3>
              <p className="text-[11px] text-slate-400">Tool: <code className="text-indigo-400">{st.tool}</code></p>
              <div className="text-[10px] font-mono text-slate-500">{st.tokens} tokens consumed</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
