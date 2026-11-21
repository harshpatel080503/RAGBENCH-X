import React from 'react';
import { Bot, Layers, ArrowRight, CheckCircle2, ShieldCheck, Flame, Scale } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';

interface AgenticAnalysisPageProps {
  demoMode: boolean;
}

export const AgenticAnalysisPage: React.FC<AgenticAnalysisPageProps> = ({ demoMode }) => {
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
          value="3.2x"
          unit="overhead"
          icon={Flame}
          delta="115ms → 368ms"
          deltaType="negative"
        />
        <MetricCard
          title="Token Inflation"
          value="4.1x"
          unit="consumption"
          icon={Bot}
          delta="380 → 1,558 tokens"
          deltaType="negative"
        />
        <MetricCard
          title="Energy Multiplication"
          value="2.8x"
          unit="joules"
          icon={Scale}
          delta="4.8J → 13.4J per query"
          deltaType="negative"
        />
        <MetricCard
          title="Multi-Hop Quality Delta"
          value="+12.4"
          unit="%"
          icon={CheckCircle2}
          delta="82.4% → 94.8% Gold Recall"
          deltaType="positive"
        />
      </div>

      {/* Step Breakdown Timeline */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <h2 className="text-sm font-semibold text-white">LangGraph Multi-Step State Machine Workflow</h2>
        <p className="text-xs text-slate-400">
          Trace of a multi-hop query (HotpotQA): Autonomous agent executing plan formation, iterative retrieval, citation verification, and synthesis.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 pt-2">
          {/* Step 1 */}
          <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 space-y-2 relative">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono text-sky-400 uppercase font-semibold">Stage 1: Planning</span>
              <span className="text-[10px] font-mono text-slate-400">42 ms</span>
            </div>
            <p className="text-xs text-slate-200 font-medium">Decompose Query</p>
            <p className="text-[11px] text-slate-400">
              Identifies sub-entities: "Scott Derrickson" &amp; "Doctor Strange" director birthplaces.
            </p>
            <div className="text-[10px] font-mono text-slate-400 bg-slate-900 px-2 py-1 rounded">
              LLM Call 1 • 64 tokens
            </div>
          </div>

          {/* Step 2 */}
          <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 space-y-2 relative">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono text-indigo-400 uppercase font-semibold">Stage 2: Tool 1</span>
              <span className="text-[10px] font-mono text-slate-400">68 ms</span>
            </div>
            <p className="text-xs text-slate-200 font-medium">search_corpus()</p>
            <p className="text-[11px] text-slate-400">
              FAISS top-3 query on primary entity. Finds Scott Derrickson Wikipedia chunk.
            </p>
            <div className="text-[10px] font-mono text-indigo-300 bg-indigo-950/40 px-2 py-1 rounded">
              Retrieval • 3 chunks (cos 0.88)
            </div>
          </div>

          {/* Step 3 */}
          <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 space-y-2 relative">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono text-purple-400 uppercase font-semibold">Stage 3: Tool 2</span>
              <span className="text-[10px] font-mono text-slate-400">114 ms</span>
            </div>
            <p className="text-xs text-slate-200 font-medium">verify_citation()</p>
            <p className="text-[11px] text-slate-400">
              Cross-validates secondary entity chunk. Verifies birthplace match: Denver, Colorado.
            </p>
            <div className="text-[10px] font-mono text-purple-300 bg-purple-950/40 px-2 py-1 rounded">
              Verification • Overlap 100%
            </div>
          </div>

          {/* Step 4 */}
          <div className="bg-slate-950 border border-emerald-900/60 rounded-lg p-3 space-y-2 relative">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono text-emerald-400 uppercase font-semibold">Stage 4: Synthesis</span>
              <span className="text-[10px] font-mono text-slate-400">144 ms</span>
            </div>
            <p className="text-xs text-slate-200 font-medium">Final Generation</p>
            <p className="text-[11px] text-slate-400">
              Grounded answer emitted with precise citations to both evidence sources.
            </p>
            <div className="text-[10px] font-mono text-emerald-300 bg-emerald-950/40 px-2 py-1 rounded">
              LLM Call 2 • 182 tokens
            </div>
          </div>
        </div>
      </div>

      {/* Track A vs Track B Trade-off Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Guardrails and Safety Panel */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
          <h2 className="text-sm font-semibold text-white flex items-center space-x-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Agent Guardrails &amp; Termination Safety</span>
          </h2>
          <div className="space-y-2 text-xs">
            <div className="flex justify-between p-2 bg-slate-950 rounded border border-slate-800/80">
              <span className="text-slate-300">Max Iterations Safety Cap</span>
              <span className="font-mono text-emerald-400">5 steps (0 runaway aborts)</span>
            </div>
            <div className="flex justify-between p-2 bg-slate-950 rounded border border-slate-800/80">
              <span className="text-slate-300">Infinite Cycle Detection</span>
              <span className="font-mono text-emerald-400">Active (MD5 state hash)</span>
            </div>
            <div className="flex justify-between p-2 bg-slate-950 rounded border border-slate-800/80">
              <span className="text-slate-300">Evidence Replay Mode Available</span>
              <span className="font-mono text-sky-400">Yes (Bypasses tool variance)</span>
            </div>
            <div className="flex justify-between p-2 bg-slate-950 rounded border border-slate-800/80">
              <span className="text-slate-300">Hallucinated Tool Call Rate</span>
              <span className="font-mono text-slate-300">0.0% (JSON Schema Enforced)</span>
            </div>
          </div>
        </div>

        {/* When to use Track B Decision Box */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
          <h2 className="text-sm font-semibold text-white">Engineering Decision Matrix (When to Pay the Tax)</h2>
          <p className="text-xs text-slate-400 leading-relaxed">
            Standard single-step RAG (Track A) is Pareto-optimal for factual, single-hop lookups, delivering <strong className="text-white">3.2x faster response times</strong> and <strong className="text-white">76% lower energy</strong>. Agentic RAG (Track B) should only be deployed when queries require multi-step reasoning, where single-step retrieval drops below 60% accuracy.
          </p>
          <div className="pt-2 flex items-center justify-between text-xs font-mono">
            <span className="text-sky-400">Single-Hop Factual: Use Native/LangChain</span>
            <span className="text-purple-400">Multi-Hop Complex: Use LangGraph Agent</span>
          </div>
        </div>
      </div>
    </div>
  );
};
