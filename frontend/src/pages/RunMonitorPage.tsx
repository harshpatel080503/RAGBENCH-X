import React, { useEffect, useState } from 'react';
import { Activity, AlertOctagon, CheckCircle2, Clock, Cpu, Pause, Play, ShieldAlert } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface RunMonitorPageProps {
  demoMode: boolean;
  activeExperimentId: string | null;
}

export const RunMonitorPage: React.FC<RunMonitorPageProps> = ({ demoMode, activeExperimentId }) => {
  const [progress, setProgress] = useState(65);
  const [doneReqs, setDoneReqs] = useState(26);
  const [totalReqs, setTotalReqs] = useState(40);
  const [currentRps, setCurrentRps] = useState(14.8);
  const [currentLatency, setCurrentLatency] = useState(118.2);
  const [logs, setLogs] = useState<string[]>([
    '[INIT] Experiment initialized: hotpotqa_pilot',
    '[WARMUP] 2 warm-up requests executed and discarded',
    '[RUN] Active benchmark window commenced with closed-loop concurrency=4',
    '[TELEMETRY] 1Hz NVML GPU power sensor active: 26.4W average',
    '[TRACE] Request q_014 completed in 112.5ms (TTFT: 42ms, Decode: 68ms)',
    '[TRACE] Request q_015 completed in 121.0ms (TTFT: 45ms, Decode: 73ms)',
    '[EVAL] Intermediate exact match score: 0.84, token F1: 0.89',
  ]);

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Active Run Monitor</h1>
          <p className="text-xs text-slate-400 mt-1">
            Real-time execution telemetry and Server-Sent Event (SSE) progress streaming
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <span className="flex items-center space-x-1.5 text-xs text-emerald-400 bg-emerald-950/40 border border-emerald-800/60 px-3 py-1.5 rounded-lg">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
            <span className="font-medium">Active: {activeExperimentId || 'exp_pilot_matrix'}</span>
          </span>

          <button
            onClick={() => {
              if (activeExperimentId) api.cancelRun(activeExperimentId);
            }}
            className="bg-rose-950/40 hover:bg-rose-900/60 text-rose-300 border border-rose-800 text-xs font-semibold px-3 py-1.5 rounded-lg flex items-center space-x-1.5 transition-colors"
          >
            <AlertOctagon className="w-3.5 h-3.5" />
            <span>Abort Run</span>
          </button>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <div className="flex justify-between text-xs">
          <span className="text-slate-300 font-medium">Benchmark Execution Progress</span>
          <span className="font-mono text-white font-bold">{doneReqs} / {totalReqs} requests ({progress}%)</span>
        </div>
        <div className="w-full bg-slate-950 rounded-full h-2.5 overflow-hidden border border-slate-800">
          <div
            className="bg-sky-500 h-2.5 rounded-full transition-all duration-500 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Live Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Current Throughput"
          value={currentRps}
          unit="req/s"
          icon={Activity}
          subtitle="Closed-loop concurrency: 4"
        />
        <MetricCard
          title="Rolling E2E Latency"
          value={currentLatency}
          unit="ms"
          icon={Clock}
          subtitle="Mean of last 10 requests"
        />
        <MetricCard
          title="Instantaneous GPU Power"
          value="26.4"
          unit="W"
          icon={Cpu}
          subtitle="GTX 1650 Ti (4GB VRAM)"
        />
        <MetricCard
          title="Failures / Timeouts"
          value="0"
          icon={CheckCircle2}
          deltaType="positive"
          subtitle="100% completion rate"
        />
      </div>

      {/* Real-time Telemetry Event Log */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h3 className="text-xs font-semibold text-white uppercase tracking-wider">
          Telemetry & Event Stream
        </h3>
        <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 font-mono text-[11px] text-slate-300 space-y-1 max-h-48 overflow-y-auto">
          {logs.map((log, i) => (
            <div key={i} className="flex space-x-2">
              <span className="text-slate-400 select-none">&gt;</span>
              <span className={log.includes('[EVAL]') ? 'text-sky-300' : log.includes('[TELEMETRY]') ? 'text-emerald-300' : 'text-slate-300'}>
                {log}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
