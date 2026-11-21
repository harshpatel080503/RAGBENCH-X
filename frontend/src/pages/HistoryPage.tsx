import React from 'react';
import { Calendar, CheckCircle2, FileSearch, Filter } from 'lucide-react';
import { DemoBadge } from '../components/common/DemoBadge';

interface HistoryPageProps {
  demoMode: boolean;
  onSelectRun: (runId: string) => void;
}

export const HistoryPage: React.FC<HistoryPageProps> = ({ demoMode, onSelectRun }) => {
  const historyRuns = [
    {
      id: 'run_pilot_native_k3_c1',
      date: '2026-11-21 09:40',
      framework: 'Native Python',
      model: 'qwen2.5:0.5b',
      dataset: 'HotpotQA Pilot',
      k: 3,
      concurrency: 1,
      requests: 20,
      f1: 0.88,
      latency: 115.4,
      status: 'COMPLETED',
    },
    {
      id: 'run_pilot_langchain_k3_c1',
      date: '2026-11-21 09:42',
      framework: 'LangChain LCEL',
      model: 'qwen2.5:0.5b',
      dataset: 'HotpotQA Pilot',
      k: 3,
      concurrency: 1,
      requests: 20,
      f1: 0.88,
      latency: 124.8,
      status: 'COMPLETED',
    },
    {
      id: 'run_pilot_llamaindex_k5_c1',
      date: '2026-11-21 09:45',
      framework: 'LlamaIndex',
      model: 'qwen2.5:0.5b',
      dataset: 'HotpotQA Pilot',
      k: 5,
      concurrency: 1,
      requests: 20,
      f1: 0.91,
      latency: 122.1,
      status: 'COMPLETED',
    },
    {
      id: 'run_pilot_langgraph_agent_k3_c1',
      date: '2026-11-21 09:48',
      framework: 'LangGraph Agent',
      model: 'qwen2.5:1.5b',
      dataset: 'HotpotQA Pilot',
      k: 3,
      concurrency: 1,
      requests: 20,
      f1: 0.94,
      latency: 412.0,
      status: 'COMPLETED',
    },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Experiment History</h1>
          <p className="text-xs text-slate-400 mt-1">
            Searchable historical database of completed benchmark runs and manifests (Prompt §18)
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs">
          <button className="bg-slate-900 border border-slate-800 text-slate-300 px-3 py-1.5 rounded-lg flex items-center space-x-1.5 hover:bg-slate-800">
            <Filter className="w-3.5 h-3.5 text-slate-400" />
            <span>Filter Runs</span>
          </button>
        </div>
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Run Identifier</th>
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">Framework</th>
                <th className="py-3 px-4">Model Checkpoint</th>
                <th className="py-3 px-4">Top-K</th>
                <th className="py-3 px-4">Concurrency</th>
                <th className="py-3 px-4">Mean Latency</th>
                <th className="py-3 px-4">Token F1</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {historyRuns.map((r) => (
                <tr
                  key={r.id}
                  onClick={() => onSelectRun(r.id)}
                  className="hover:bg-slate-800/40 cursor-pointer transition-colors"
                >
                  <td className="py-3 px-4 font-mono font-medium text-sky-400">{r.id}</td>
                  <td className="py-3 px-4 text-slate-400 flex items-center space-x-1.5 mt-0.5">
                    <Calendar className="w-3.5 h-3.5 text-slate-400" />
                    <span>{r.date}</span>
                  </td>
                  <td className="py-3 px-4 text-white font-medium">{r.framework}</td>
                  <td className="py-3 px-4 font-mono text-slate-300">{r.model}</td>
                  <td className="py-3 px-4 font-mono">{r.k}</td>
                  <td className="py-3 px-4 font-mono">{r.concurrency}</td>
                  <td className="py-3 px-4 font-mono">{r.latency} ms</td>
                  <td className="py-3 px-4 font-mono font-semibold text-emerald-400">{r.f1}</td>
                  <td className="py-3 px-4">
                    <span className="bg-emerald-950/60 text-emerald-400 border border-emerald-800/60 px-2 py-0.5 rounded text-[10px] font-mono">
                      {r.status}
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
