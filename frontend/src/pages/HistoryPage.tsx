import React, { useEffect, useState } from 'react';
import { Calendar, CheckCircle2, FileSearch, Filter, RefreshCw, ChevronLeft, ChevronRight } from 'lucide-react';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface HistoryPageProps {
  demoMode: boolean;
  onSelectRun: (runId: string) => void;
}

export const HistoryPage: React.FC<HistoryPageProps> = ({ demoMode, onSelectRun }) => {
  const [runs, setRuns] = useState<any[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(0);
  const [selectedFramework, setSelectedFramework] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);

  const limit = 15;

  const fetchRuns = () => {
    setLoading(true);
    api.getRunsHistory(limit, page * limit, selectedFramework || undefined)
      .then((data) => {
        setRuns(data.runs || []);
        setTotal(data.total || 0);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  };

  useEffect(() => {
    fetchRuns();
  }, [page, selectedFramework]);

  const totalPages = Math.ceil(total / limit);

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Experiment History</h1>
          <p className="text-xs text-slate-400 mt-1">
            Searchable historical database of completed benchmark runs and manifests ({total} runs in SQLite)
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs">
          <div className="flex items-center space-x-1 bg-slate-900 border border-slate-800 rounded-lg p-1">
            {['', 'native', 'langchain', 'llamaindex', 'langgraph'].map((fw) => (
              <button
                key={fw}
                onClick={() => { setSelectedFramework(fw); setPage(0); }}
                className={`px-2.5 py-1 rounded text-[11px] font-medium transition-colors ${
                  selectedFramework === fw ? 'bg-sky-600 text-white font-semibold' : 'text-slate-400 hover:text-white'
                }`}
              >
                {fw === '' ? 'All Frameworks' : fw}
              </button>
            ))}
          </div>

          <button
            onClick={fetchRuns}
            className="bg-slate-900 border border-slate-800 text-slate-300 p-2 rounded-lg hover:bg-slate-800"
            title="Refresh database"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-slate-400 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Run Identifier</th>
                <th className="py-3 px-4">Framework</th>
                <th className="py-3 px-4">Model Checkpoint</th>
                <th className="py-3 px-4">Top-K</th>
                <th className="py-3 px-4">Concurrency</th>
                <th className="py-3 px-4">Mean Latency</th>
                <th className="py-3 px-4">Throughput</th>
                <th className="py-3 px-4">Energy / Req</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {runs.map((run) => (
                <tr
                  key={run.run_id}
                  onClick={() => onSelectRun(run.run_id)}
                  className="hover:bg-slate-800/50 cursor-pointer transition-colors"
                >
                  <td className="py-3 px-4 text-white font-medium max-w-[200px] truncate" title={run.run_id}>
                    {run.run_id}
                  </td>
                  <td className="py-3 px-4">
                    <span className="text-sky-400 font-semibold">{run.framework}</span>
                  </td>
                  <td className="py-3 px-4 text-slate-300">{run.model}</td>
                  <td className="py-3 px-4 text-slate-400">k = {run.retrieval_depth}</td>
                  <td className="py-3 px-4 text-slate-400">c = {run.concurrency}</td>
                  <td className="py-3 px-4 text-white font-bold">
                    {run.mean_latency_ms != null ? `${run.mean_latency_ms.toFixed(1)} ms` : '--'}
                  </td>
                  <td className="py-3 px-4 text-slate-300">
                    {run.throughput_rps != null ? `${run.throughput_rps.toFixed(2)} rps` : '--'}
                  </td>
                  <td className="py-3 px-4 text-emerald-400">
                    {run.joules_per_request != null ? `${run.joules_per_request.toFixed(2)} J` : '--'}
                  </td>
                  <td className="py-3 px-4 font-sans">
                    <span className="bg-emerald-950/60 text-emerald-400 border border-emerald-800/60 px-2 py-0.5 rounded text-[10px] font-semibold flex items-center w-fit space-x-1">
                      <CheckCircle2 className="w-2.5 h-2.5" />
                      <span>{run.status}</span>
                    </span>
                  </td>
                </tr>
              ))}
              {runs.length === 0 && !loading && (
                <tr>
                  <td colSpan={9} className="py-8 text-center text-slate-500 font-sans">
                    No runs found matching the selected filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Bar */}
        <div className="p-3 bg-slate-950/60 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
          <div>
            Showing <span className="font-semibold text-white">{runs.length > 0 ? page * limit + 1 : 0}</span> to{' '}
            <span className="font-semibold text-white">{Math.min(total, (page + 1) * limit)}</span> of{' '}
            <span className="font-semibold text-white">{total}</span> recorded runs
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              disabled={page === 0}
              className="p-1 rounded bg-slate-900 border border-slate-800 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-800"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <span className="font-mono text-slate-300">
              Page {page + 1} of {Math.max(1, totalPages)}
            </span>
            <button
              onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
              disabled={page >= totalPages - 1}
              className="p-1 rounded bg-slate-900 border border-slate-800 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-800"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
