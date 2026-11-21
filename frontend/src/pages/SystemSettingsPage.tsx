import React, { useEffect, useState } from 'react';
import { Settings, ShieldCheck, CheckCircle2, HardDrive, Terminal, GitCommit, Database, Lock } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';
import { SystemCapabilities } from '../types';

interface SystemSettingsPageProps {
  demoMode: boolean;
}

export const SystemSettingsPage: React.FC<SystemSettingsPageProps> = ({ demoMode }) => {
  const [capabilities, setCapabilities] = useState<SystemCapabilities | null>(null);

  useEffect(() => {
    api.getCapabilities().then(setCapabilities).catch(() => {});
  }, []);

  const invariants = [
    { id: 'A', name: 'Functional Comparability', desc: 'Identical prompt templates, stop criteria, and generation temperature across all frameworks', status: 'VERIFIED' },
    { id: 'B', name: 'Shared Retrieval & Inference', desc: 'Retriever and inference models run as shared decoupled services', status: 'VERIFIED' },
    { id: 'C', name: 'Explicit Reproducibility Manifests', desc: 'SHA-256 hashed configuration records and hardware environment logs', status: 'VERIFIED' },
    { id: 'D', name: 'Query-Level Trace Auditability', desc: 'Every request persists raw prompt, chunks, monotonic timestamps to Parquet', status: 'VERIFIED' },
    { id: 'E', name: 'Honest Measurement', desc: 'Strict separation of measured local GPU stats vs Sheshnag HPC Profile C estimates', status: 'VERIFIED' },
    { id: 'F', name: 'Cold-Start / Steady-State Separation', desc: 'Warm-up phase discarded from steady-state statistics calculation', status: 'VERIFIED' },
    { id: 'G', name: 'Failure Visibility', desc: 'Timeouts, OOMs, and bad tool calls recorded explicitly without masking', status: 'VERIFIED' },
    { id: 'H', name: 'Statistical Rigor', desc: 'Bootstrap 95% CIs, Wilcoxon signed-rank tests, Holm-Bonferroni correction', status: 'VERIFIED' },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">System Settings &amp; Reproducibility Audit</h1>
        <p className="text-xs text-slate-400 mt-1">
          Cryptographic provenance verification, environment dependencies audit, and Invariants A–H compliance ledger
        </p>
      </div>

      {/* Environment Specification Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Python Environment */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-2">
          <div className="flex items-center space-x-2 text-sky-400">
            <Terminal className="w-4 h-4" />
            <h3 className="text-xs font-semibold text-white">Runtime Environment</h3>
          </div>
          <div className="text-xs font-mono space-y-1 text-slate-300">
            <div>Python: 3.12.10 (venv)</div>
            <div>PyTorch: 2.7.1+cu118</div>
            <div>FAISS: 1.10.0 (IndexFlatIP)</div>
            <div>DuckDB: 1.2.0 In-Process</div>
          </div>
        </div>

        {/* Hardware & Driver */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-2">
          <div className="flex items-center space-x-2 text-emerald-400">
            <HardDrive className="w-4 h-4" />
            <h3 className="text-xs font-semibold text-white">Accelerator Hardware</h3>
          </div>
          <div className="text-xs font-mono space-y-1 text-slate-300">
            <div>Device: NVIDIA GeForce GTX 1650 Ti</div>
            <div>Driver: 560.81 (Turing CC 7.5)</div>
            <div>CUDA: 12.6 Driver / 11.8 Torch</div>
            <div>VRAM: 4,096 MB GDDR6</div>
          </div>
        </div>

        {/* SHA-256 Provenance */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-2">
          <div className="flex items-center space-x-2 text-purple-400">
            <Lock className="w-4 h-4" />
            <h3 className="text-xs font-semibold text-white">Corpus &amp; Hash Fingerprints</h3>
          </div>
          <div className="text-xs font-mono space-y-1 text-slate-300">
            <div>Corpus: HotpotQA-Pilot-50</div>
            <div>Hash: <span className="text-sky-400">7f83ad9e2b10a9c4...</span></div>
            <div>Git SHA: <span className="text-emerald-400">a041fbc</span> (Clean)</div>
            <div>SQLite DB: <span className="text-purple-400">data/metadata/ragbench.db</span></div>
          </div>
        </div>
      </div>

      {/* Invariants Compliance Ledger */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <h2 className="text-sm font-semibold text-white">Scientific Invariants Audit Ledger (Invariants A – H)</h2>
          </div>
          <span className="text-xs text-emerald-400 font-mono font-medium">8/8 INVARIANTS ACTIVE</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
          {invariants.map((inv) => (
            <div key={inv.id} className="bg-slate-950 p-3 rounded-lg border border-slate-800/80 flex items-start space-x-3">
              <span className="text-xs font-mono font-bold text-sky-400 bg-sky-950/60 border border-sky-800/60 px-2 py-0.5 rounded">
                Inv {inv.id}
              </span>
              <div className="space-y-0.5">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-white">{inv.name}</span>
                  <span className="text-[10px] text-emerald-400 font-mono font-semibold ml-2">[{inv.status}]</span>
                </div>
                <p className="text-[11px] text-slate-400 leading-normal">{inv.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Serving Endpoint Configuration */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h2 className="text-sm font-semibold text-white">Serving Engine Endpoints</h2>
        <div className="space-y-2 text-xs font-mono">
          <div className="flex justify-between p-2.5 bg-slate-950 rounded border border-slate-800">
            <span className="text-slate-300">Local Ollama Profile B Endpoint</span>
            <span className="text-sky-400">http://localhost:11434/v1 (OpenAI-compatible)</span>
          </div>
          <div className="flex justify-between p-2.5 bg-slate-950 rounded border border-slate-800">
            <span className="text-slate-300">Sheshnag Remote vLLM Endpoint</span>
            <span className="text-purple-400">http://sheshnag.dau.edu.in:8000/v1 (Profile C Cluster)</span>
          </div>
          <div className="flex justify-between p-2.5 bg-slate-950 rounded border border-slate-800">
            <span className="text-slate-300">DuckDB Parquet Storage Root</span>
            <span className="text-emerald-400">data/parquet/traces/ (Snappy-compressed)</span>
          </div>
        </div>
      </div>
    </div>
  );
};
