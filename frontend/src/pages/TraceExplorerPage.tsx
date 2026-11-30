import React, { useEffect, useState } from 'react';
import { FileSearch, Clock, CheckCircle2, ChevronRight, Layers, FileText, Database } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface TraceExplorerPageProps {
  demoMode: boolean;
}

export const TraceExplorerPage: React.FC<TraceExplorerPageProps> = ({ demoMode }) => {
  const [data, setData] = useState<any>(null);
  const [selectedSpan, setSelectedSpan] = useState<string>('retrieval.dense');
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    api.getTraceAnalytics()
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  const totalDuration = data?.total_latency_ms ?? 115.4;
  const spans = data?.spans ?? [
    { name: 'orchestration.in', start_ms: 0.0, duration_ms: 0.22, color: 'bg-indigo-500', desc: 'Request deserialization & trace header propagation' },
    { name: 'retrieval.dense', start_ms: 0.22, duration_ms: 12.45, color: 'bg-sky-500', desc: 'FAISS inner-product vector search on 50-chunk HotpotQA corpus' },
    { name: 'prompt.assembly', start_ms: 12.67, duration_ms: 0.05, color: 'bg-blue-500', desc: 'Context budgeting truncation & template formatting' },
    { name: 'inference.prefill (TTFT)', start_ms: 12.72, duration_ms: 45.20, color: 'bg-amber-500', desc: 'Prompt prefill compute on Turing Tensor Cores' },
    { name: 'inference.decode (TPOT)', start_ms: 57.92, duration_ms: 57.20, color: 'bg-purple-500', desc: 'Autoregressive decoding at 21.8 ms/token (46 tokens)' },
    { name: 'parsing.citations', start_ms: 115.12, duration_ms: 0.28, color: 'bg-emerald-500', desc: 'Regex extraction & ground truth citation validation' },
  ];

  const retrievedChunks = data?.retrieved_chunks ?? [
    {
      chunk_id: 'doc_scott_derrickson_chunk_00',
      title: 'Scott Derrickson',
      similarity: 0.892,
      is_gold: true,
      text: 'Scott Derrickson (born July 16, 1966) is an American director, screenwriter and producer. He lives in Los Angeles, California. He is best known for directing horror films such as Sinister and the Marvel Cinematic Universe superhero film Doctor Strange...',
    },
    {
      chunk_id: 'doc_doctor_strange_chunk_00',
      title: 'Doctor Strange (2016 film)',
      similarity: 0.814,
      is_gold: true,
      text: 'Doctor Strange is a 2016 American superhero film based on the Marvel Comics character of the same name. Produced by Marvel Studios and distributed by Walt Disney Studios Motion Pictures, it was directed by Scott Derrickson from a screenplay he wrote...',
    },
  ];

  const curSpan = spans.find((s: any) => s.name === selectedSpan) || spans[1];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Request-Level Trace &amp; Span Inspector</h1>
        <p className="text-xs text-slate-400 mt-1">
          Sub-millisecond monotonic span waterfall, attention prefill vs decode isolation, and retrieved evidence inspection
        </p>
      </div>

      {/* Query Banner */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-2">
        <div className="flex items-center justify-between text-xs">
          <span className="font-mono text-slate-400">Request ID: {data?.request_id ?? 'req_pilot_001_live'} • HotpotQA Pilot Question #1</span>
          <span className="text-emerald-400 font-mono font-semibold">Total Latency: {totalDuration} ms</span>
        </div>
        <p className="text-sm font-medium text-white">
          "{data?.question ?? 'What is the nationality of the director of Doctor Strange (2016 film)?'}"
        </p>
      </div>

      {/* Flame Graph / Waterfall */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white">Execution Span Waterfall Chart</h2>
          <span className="text-xs text-slate-400 font-mono">Monotonic microsecond clock</span>
        </div>

        <div className="space-y-2 pt-2">
          {spans.map((span: any, idx: number) => {
            const leftPct = (span.start_ms / totalDuration) * 100;
            const widthPct = Math.max(1.2, (span.duration_ms / totalDuration) * 100);

            return (
              <div
                key={idx}
                onClick={() => setSelectedSpan(span.name)}
                className={`p-2.5 rounded-lg border transition-all cursor-pointer ${
                  selectedSpan === span.name
                    ? 'bg-slate-800 border-sky-500/50'
                    : 'bg-slate-950 border-slate-800/80 hover:bg-slate-900'
                }`}
              >
                <div className="flex justify-between text-xs mb-1">
                  <span className="font-mono text-slate-200">{span.name}</span>
                  <span className="font-mono text-sky-400">{span.duration_ms.toFixed(2)} ms</span>
                </div>
                <div className="w-full h-3 bg-slate-900 rounded overflow-hidden relative">
                  <div
                    className={`h-full ${span.color} rounded`}
                    style={{ marginLeft: `${leftPct}%`, width: `${widthPct}%` }}
                  ></div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Selected Span Details */}
        <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-xs text-slate-300 flex items-center justify-between">
          <div>
            <span className="text-slate-400 font-mono">Selected Span: </span>
            <span className="font-semibold text-sky-400 font-mono">{curSpan.name}</span>
            <span className="text-slate-400 ml-3">({curSpan.duration_ms.toFixed(2)} ms)</span>
            <p className="text-[11px] text-slate-400 mt-0.5">{curSpan.desc}</p>
          </div>
          <span className="text-[10px] font-mono bg-slate-800 text-slate-300 px-2 py-1 rounded">
            {((curSpan.duration_ms / totalDuration) * 100).toFixed(1)}% of E2E
          </span>
        </div>
      </div>

      {/* Retrieved Evidence Chunks */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h2 className="text-sm font-semibold text-white">Retrieved Evidence Documents (FAISS k={retrievedChunks.length})</h2>
        <div className="space-y-3">
          {retrievedChunks.map((chunk: any) => (
            <div key={chunk.chunk_id} className="p-3.5 bg-slate-950 border border-slate-800/80 rounded-lg space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <div className="flex items-center space-x-2">
                  <span className="font-bold text-white">{chunk.title}</span>
                  <span className="font-mono text-slate-500 text-[10px]">[{chunk.chunk_id}]</span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="text-sky-400 font-mono text-[11px]">Cosine Sim: {chunk.similarity}</span>
                  {chunk.is_gold && (
                    <span className="bg-emerald-950 text-emerald-400 border border-emerald-800 px-1.5 py-0.5 rounded text-[9px] font-bold">
                      GOLD EVIDENCE
                    </span>
                  )}
                </div>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed font-sans">{chunk.text}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
