import React, { useEffect, useState } from 'react';
import { Activity, AlertOctagon, CheckCircle2, Clock, Cpu, Play, HardDrive, RefreshCw } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';
import { LiveResources } from '../types';

interface RunMonitorPageProps {
  demoMode: boolean;
  activeExperimentId: string | null;
  onNavigate: (page: string) => void;
}

export const RunMonitorPage: React.FC<RunMonitorPageProps> = ({
  demoMode,
  activeExperimentId,
  onNavigate,
}) => {
  const [liveResources, setLiveResources] = useState<LiveResources | null>(null);
  const [progress, setProgress] = useState(0);
  const [doneReqs, setDoneReqs] = useState(0);
  const [totalReqs, setTotalReqs] = useState(0);
  const [currentRps, setCurrentRps] = useState(0.0);
  const [currentLatency, setCurrentLatency] = useState(0.0);
  const [status, setStatus] = useState<'IDLE' | 'RUNNING' | 'COMPLETED' | 'ERROR'>(
    activeExperimentId ? 'RUNNING' : 'IDLE'
  );
  const [logs, setLogs] = useState<string[]>([]);

  // 1. Live hardware telemetry polling (always reflects real nvidia-smi / psutil stats)
  useEffect(() => {
    const fetchResources = () => {
      api.getLiveResources()
        .then(setLiveResources)
        .catch(() => {});
    };

    fetchResources();
    const timer = setInterval(fetchResources, 1500);
    return () => clearInterval(timer);
  }, []);

  // 2. SSE Listener for active experiment
  useEffect(() => {
    if (!activeExperimentId) {
      setStatus('IDLE');
      setProgress(0);
      setDoneReqs(0);
      setTotalReqs(0);
      return;
    }

    setStatus('RUNNING');
    setLogs((prev) => [
      ...prev,
      `[${new Date().toLocaleTimeString()}] Subscribed to live SSE telemetry stream for ${activeExperimentId}`,
    ]);

    const es = new EventSource(`/api/runs/${activeExperimentId}/events`);

    let latencies: number[] = [];
    let startTime = Date.now();

    es.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.type === 'progress') {
          setDoneReqs(data.done);
          setTotalReqs(data.total);
          const pct = Math.round((data.done / Math.max(1, data.total)) * 100);
          setProgress(pct);

          if (data.latency_ms) {
            latencies.push(data.latency_ms);
            if (latencies.length > 10) latencies.shift();
            const avgLat = latencies.reduce((a, b) => a + b, 0) / latencies.length;
            setCurrentLatency(Math.round(avgLat * 10) / 10);
          }

          const elapsedSec = (Date.now() - startTime) / 1000.0;
          if (elapsedSec > 0.5) {
            setCurrentRps(Math.round((data.done / elapsedSec) * 10) / 10);
          }

          setLogs((prev) => [
            ...prev.slice(-30),
            `[TRACE] ${data.run_id} — Req ${data.done}/${data.total} completed in ${data.latency_ms?.toFixed(1) || 0}ms`,
          ]);
        } else if (data.type === 'complete') {
          setStatus('COMPLETED');
          setProgress(100);
          setLogs((prev) => [
            ...prev,
            `[COMPLETED] Experiment ${activeExperimentId} finished. ${data.manifests_count || 0} run manifests archived.`,
          ]);
          es.close();
        } else if (data.type === 'error') {
          setStatus('ERROR');
          setLogs((prev) => [...prev, `[ERROR] ${data.message || 'Run failed'}`]);
          es.close();
        }
      } catch (err) {
        console.error('SSE parse error:', err);
      }
    };

    es.onerror = () => {
      es.close();
    };

    return () => {
      es.close();
    };
  }, [activeExperimentId]);

  const gpuUtil = liveResources?.gpu_util_percent ?? 0.0;
  const vramUsed = liveResources?.vram_used_mb ?? 0;
  const powerW = liveResources?.power_watts ?? 2.0;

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
          {status === 'RUNNING' ? (
            <span className="flex items-center space-x-1.5 text-xs text-emerald-400 bg-emerald-950/40 border border-emerald-800/60 px-3 py-1.5 rounded-lg">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
              <span className="font-medium">Active: {activeExperimentId}</span>
            </span>
          ) : status === 'COMPLETED' ? (
            <span className="flex items-center space-x-1.5 text-xs text-sky-400 bg-sky-950/40 border border-sky-800/60 px-3 py-1.5 rounded-lg">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span className="font-medium">Completed: {activeExperimentId}</span>
            </span>
          ) : (
            <span className="flex items-center space-x-1.5 text-xs text-slate-400 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg">
              <span className="w-2 h-2 rounded-full bg-slate-500" />
              <span className="font-medium">Standby / Idle</span>
            </span>
          )}

          {status === 'RUNNING' && (
            <button
              onClick={() => {
                if (activeExperimentId) api.cancelRun(activeExperimentId);
                setStatus('IDLE');
              }}
              className="bg-rose-950/40 hover:bg-rose-900/60 text-rose-300 border border-rose-800 text-xs font-semibold px-3 py-1.5 rounded-lg flex items-center space-x-1.5 transition-colors"
            >
              <AlertOctagon className="w-3.5 h-3.5" />
              <span>Abort Run</span>
            </button>
          )}
        </div>
      </div>

      {/* Standby Banner if no experiment is currently executing */}
      {status === 'IDLE' && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="space-y-1">
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-slate-500 inline-block"></span>
              <span>No Active Benchmark Currently Running</span>
            </h3>
            <p className="text-xs text-slate-400">
              The NVIDIA GPU is currently in low-power idle state (<code className="text-sky-400">0% SM</code>, <code className="text-sky-400">0 MiB VRAM</code>). To execute an actual benchmark sweep on hardware, launch a run from the Experiment Builder.
            </p>
          </div>
          <button
            onClick={() => onNavigate('builder')}
            className="bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold px-4 py-2 rounded-lg flex items-center space-x-1.5 shrink-0 transition-colors shadow-lg shadow-sky-600/20"
          >
            <Play className="w-3.5 h-3.5" />
            <span>Launch New Experiment</span>
          </button>
        </div>
      )}

      {/* Progress Bar (when running or completed) */}
      {status !== 'IDLE' && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
          <div className="flex justify-between text-xs">
            <span className="text-slate-300 font-medium">Benchmark Execution Progress</span>
            <span className="font-mono text-white font-bold">{doneReqs} / {totalReqs} requests ({progress}%)</span>
          </div>
          <div className="w-full bg-slate-950 rounded-full h-2.5 overflow-hidden border border-slate-800">
            <div
              className={`h-2.5 rounded-full transition-all duration-500 ease-out ${
                status === 'COMPLETED' ? 'bg-emerald-500' : 'bg-sky-500'
              }`}
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Live Hardware & Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Current Throughput"
          value={status === 'RUNNING' ? currentRps.toFixed(1) : '0.0'}
          unit="req/s"
          icon={Activity}
          subtitle={status === 'RUNNING' ? 'Active closed-loop driver' : 'Idle (No active load)'}
        />
        <MetricCard
          title="Rolling E2E Latency"
          value={status === 'RUNNING' ? currentLatency.toFixed(1) : '--'}
          unit="ms"
          icon={Clock}
          subtitle={status === 'RUNNING' ? 'Mean of last 10 requests' : 'Idle'}
        />
        <MetricCard
          title="Live GPU Power Draw"
          value={powerW.toFixed(1)}
          unit="W"
          icon={Cpu}
          subtitle={`GTX 1650 Ti (${gpuUtil.toFixed(0)}% SM, ${vramUsed}MB VRAM)`}
        />
        <MetricCard
          title="Hardware State"
          value={gpuUtil > 10 ? 'ACTIVE' : 'IDLE'}
          icon={HardDrive}
          deltaType={gpuUtil > 10 ? 'positive' : 'neutral'}
          subtitle={gpuUtil > 10 ? 'Compute core engaged' : 'Standby (nvidia-smi 0%)'}
        />
      </div>

      {/* Real-time Telemetry Event Log */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-semibold text-white uppercase tracking-wider">
            Telemetry &amp; Event Stream
          </h3>
          <span className="text-[10px] text-slate-500 font-mono">
            {status === 'RUNNING' ? 'Live SSE Stream Active' : 'Standby'}
          </span>
        </div>
        <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 font-mono text-[11px] text-slate-300 space-y-1 max-h-48 overflow-y-auto">
          {logs.length > 0 ? (
            logs.map((log, i) => (
              <div key={i} className="flex space-x-2">
                <span className="text-slate-400 select-none">&gt;</span>
                <span
                  className={
                    log.includes('[COMPLETED]')
                      ? 'text-emerald-400 font-semibold'
                      : log.includes('[ERROR]')
                      ? 'text-rose-400'
                      : log.includes('[TRACE]')
                      ? 'text-sky-300'
                      : 'text-slate-300'
                  }
                >
                  {log}
                </span>
              </div>
            ))
          ) : (
            <div className="text-slate-500 italic py-2 text-center">
              No active events streamed yet. Launch an experiment from the Experiment Builder to view live request-level trace propagation.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
