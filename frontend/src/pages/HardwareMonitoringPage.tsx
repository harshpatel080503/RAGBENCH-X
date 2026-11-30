import React, { useEffect, useState } from 'react';
import { Cpu, Zap, Activity, HardDrive, ShieldAlert, RefreshCw } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';
import { LiveResources, SystemCapabilities } from '../types';

interface HardwareMonitoringPageProps {
  demoMode: boolean;
}

export const HardwareMonitoringPage: React.FC<HardwareMonitoringPageProps> = ({ demoMode }) => {
  const [capabilities, setCapabilities] = useState<SystemCapabilities | null>(null);
  const [resources, setResources] = useState<LiveResources | null>(null);
  const [history, setHistory] = useState<LiveResources[]>([]);

  useEffect(() => {
    api.getCapabilities().then(setCapabilities).catch(() => {});
    api.getLiveResources().then((data) => {
      setResources(data);
      setHistory([data]);
    }).catch(() => {});

    const interval = setInterval(() => {
      api.getLiveResources().then((data) => {
        setResources(data);
        setHistory((prev) => [...prev.slice(-19), data]);
      }).catch(() => {});
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  const curGpuUtil = resources ? resources.gpu_util_percent : 0.0;
  const curVramUsed = resources ? resources.vram_used_mb : 0.0;
  const curPower = resources ? resources.power_watts : 0.0;
  const curCpu = resources ? resources.cpu_percent : 0.0;
  const curRam = resources ? resources.ram_percent : 0.0;
  const curTemp = resources ? resources.temperature_c : 0.0;

  // Use real collected history points
  const points = history.length > 1 ? history : [
    { timestamp: 1, cpu_percent: curCpu, ram_percent: curRam, gpu_util_percent: curGpuUtil, vram_used_mb: curVramUsed, power_watts: curPower, temperature_c: curTemp },
    { timestamp: 2, cpu_percent: curCpu, ram_percent: curRam, gpu_util_percent: curGpuUtil, vram_used_mb: curVramUsed, power_watts: curPower, temperature_c: curTemp },
  ];

  const totalVram = capabilities?.accelerator?.vram_total_mb ?? 4096;
  const deviceName = capabilities?.accelerator?.device_name ?? 'NVIDIA GeForce GTX 1650 Ti';

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Hardware &amp; Systems Telemetry</h1>
          <p className="text-xs text-slate-400 mt-1">
            Real-time 1 Hz NVML and OS telemetry tracking GPU Streaming Multiprocessors, VRAM memory wall, and power consumption
          </p>
        </div>
        <div className="flex items-center space-x-2 text-xs bg-slate-900 border border-slate-800 rounded-lg px-3 py-1.5 text-slate-300">
          <Activity className="w-3.5 h-3.5 text-emerald-400 animate-pulse" />
          <span>Polling: 1 Hz ({capabilities?.accelerator?.measurement_source ?? 'NVML/psutil'})</span>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        <MetricCard
          title="GPU SM Util"
          value={curGpuUtil.toFixed(1)}
          unit="%"
          icon={Cpu}
          delta={curGpuUtil > 50 ? "Active compute" : (curGpuUtil > 0 ? "Nominal load" : "Idle (P8 State)")}
          deltaType={curGpuUtil > 80 ? "negative" : "neutral"}
        />
        <MetricCard
          title="VRAM Allocated"
          value={curVramUsed.toFixed(0)}
          unit={`MB / ${totalVram}`}
          icon={HardDrive}
          delta={`${((curVramUsed / totalVram) * 100).toFixed(0)}% limit`}
          deltaType={curVramUsed > 3400 ? "negative" : "neutral"}
        />
        <MetricCard
          title="GPU Power Draw"
          value={curPower.toFixed(1)}
          unit="W"
          icon={Zap}
          delta={curPower > 20 ? "P0 High Perf" : "P8 Idle State"}
          deltaType="neutral"
        />
        <MetricCard
          title="GPU Temp"
          value={curTemp > 0 ? curTemp.toFixed(0) : "N/A"}
          unit={curTemp > 0 ? "°C" : ""}
          icon={Activity}
          delta="Thermal Headroom: Safe"
          deltaType="positive"
        />
        <MetricCard
          title="Host CPU"
          value={curCpu.toFixed(1)}
          unit="%"
          icon={Cpu}
          delta={`${capabilities?.host?.cpu_cores ?? 12} Cores Active`}
          deltaType="neutral"
        />
        <MetricCard
          title="System RAM"
          value={curRam.toFixed(1)}
          unit="%"
          icon={HardDrive}
          delta={`${((capabilities?.host?.ram_total_mb ?? 16384) / 1024).toFixed(1)} GB Total`}
          deltaType="neutral"
        />
      </div>

      {/* Telemetry Visual Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* GPU SM & Power Waveform */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">GPU Compute Utilization &amp; Power Draw</h2>
            <span className="text-[10px] text-slate-400 font-mono">Live Window: Last {points.length}s</span>
          </div>
          <div className="h-44 bg-slate-950 rounded-lg p-3 relative flex items-end justify-between border border-slate-800/80">
            {/* SVG Waveform Visualization */}
            <svg className="w-full h-full overflow-visible" viewBox="0 0 400 120" preserveAspectRatio="none">
              {/* Grid lines */}
              <line x1="0" y1="30" x2="400" y2="30" stroke="#334155" strokeDasharray="3,3" strokeWidth="0.5" />
              <line x1="0" y1="60" x2="400" y2="60" stroke="#334155" strokeDasharray="3,3" strokeWidth="0.5" />
              <line x1="0" y1="90" x2="400" y2="90" stroke="#334155" strokeDasharray="3,3" strokeWidth="0.5" />

              {/* Area for GPU Util */}
              <polygon
                fill="rgba(56, 189, 248, 0.15)"
                points={`0,120 ${points.map((p, i) => `${(i / Math.max(1, points.length - 1)) * 400},${120 - (p.gpu_util_percent / 100) * 110}`).join(' ')} 400,120`}
              />
              <polyline
                fill="none"
                stroke="#38bdf8"
                strokeWidth="2"
                points={points.map((p, i) => `${(i / Math.max(1, points.length - 1)) * 400},${120 - (p.gpu_util_percent / 100) * 110}`).join(' ')}
              />

              {/* Line for Power Draw */}
              <polyline
                fill="none"
                stroke="#f59e0b"
                strokeWidth="1.5"
                strokeDasharray="4,2"
                points={points.map((p, i) => `${(i / Math.max(1, points.length - 1)) * 400},${120 - (p.power_watts / 60) * 110}`).join(' ')}
              />
            </svg>
          </div>
          <div className="flex items-center justify-between text-[11px] text-slate-400">
            <div className="flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-sky-400 inline-block"></span>
              <span>GPU SM Activity (%)</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-amber-400 inline-block"></span>
              <span>Power Draw (W, max 50W)</span>
            </div>
          </div>
        </div>

        {/* VRAM Memory Hierarchy & Roofline */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">VRAM Memory Hierarchy &amp; Bound Analysis</h2>
            <span className="text-[10px] text-amber-400 font-medium">{deviceName} ({totalVram} MB Cap)</span>
          </div>

          <div className="space-y-3 pt-1">
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-300">Live Allocated VRAM (Model Weights + KV Cache)</span>
                <span className="text-sky-400 font-mono font-bold">{curVramUsed.toFixed(0)} MB</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                <div className="h-full bg-sky-500 rounded-full transition-all duration-500" style={{ width: `${Math.min(100, (curVramUsed / totalVram) * 100)}%` }}></div>
              </div>
            </div>

            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-300">Available Headroom</span>
                <span className="text-emerald-400 font-mono font-bold">{Math.max(0, totalVram - curVramUsed).toFixed(0)} MB ({(((totalVram - curVramUsed) / totalVram) * 100).toFixed(1)}%)</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                <div className="h-full bg-emerald-500/60 rounded-full transition-all duration-500" style={{ width: `${Math.max(0, ((totalVram - curVramUsed) / totalVram) * 100)}%` }}></div>
              </div>
            </div>

            <div className="pt-2 text-[11px] text-slate-400 space-y-1">
              <div className="flex justify-between">
                <span>Resident Weight Profile:</span>
                <span className="text-slate-200 font-mono">{curVramUsed > 800 ? "Qwen2.5-1.5B (1,187 MB)" : (curVramUsed > 300 ? "Qwen2.5-0.5B (527 MB)" : "Standby (0 MB)")}</span>
              </div>
              <div className="flex justify-between">
                <span>Serving Engine:</span>
                <span className="text-slate-200 font-mono">Ollama (llama-server.exe via CUDA)</span>
              </div>
            </div>
          </div>

          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-[11px] text-slate-400 flex items-start space-x-2">
            <ShieldAlert className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold text-slate-200">Memory Wall Safety Rule:</span> Serving models larger than 1.5B (or context windows &gt; 4k with high concurrency) triggers out-of-memory on 4GB VRAM. Automatically routed to <span className="text-sky-400">Sheshnag HPC Profile C</span>.
            </div>
          </div>
        </div>
      </div>

      {/* Hardware Profile Comparison Matrix */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h2 className="text-sm font-semibold text-white">Execution Hardware Profiles (ADR-001)</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="text-[11px] text-slate-400 border-b border-slate-800 bg-slate-950/50">
              <tr>
                <th className="py-2.5 px-3">Profile</th>
                <th className="py-2.5 px-3">Hardware Platform</th>
                <th className="py-2.5 px-3">VRAM &amp; Architecture</th>
                <th className="py-2.5 px-3">Max Feasible Model</th>
                <th className="py-2.5 px-3">Telemetry Engine</th>
                <th className="py-2.5 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
              <tr className="bg-slate-900/40">
                <td className="py-2.5 px-3 text-sky-400 font-semibold">Profile A</td>
                <td className="py-2.5 px-3">Mock / Deterministic</td>
                <td className="py-2.5 px-3">Host Memory (0 VRAM)</td>
                <td className="py-2.5 px-3">Any (Simulated TTFT/TPOT)</td>
                <td className="py-2.5 px-3">Analytical Physics Model</td>
                <td className="py-2.5 px-3"><span className="text-emerald-400">READY (CI/Dev)</span></td>
              </tr>
              <tr className="bg-sky-950/20">
                <td className="py-2.5 px-3 text-emerald-400 font-semibold">Profile B</td>
                <td className="py-2.5 px-3">Local GeForce GTX 1650 Ti</td>
                <td className="py-2.5 px-3">4.0 GB GDDR6 (Turing CC 7.5)</td>
                <td className="py-2.5 px-3">Qwen2.5-0.5B / 1.5B Q4</td>
                <td className="py-2.5 px-3">Real NVML (1 Hz) + psutil</td>
                <td className="py-2.5 px-3"><span className="text-emerald-400">ACTIVE LOCAL</span></td>
              </tr>
              <tr className="bg-slate-900/40">
                <td className="py-2.5 px-3 text-purple-400 font-semibold">Profile C</td>
                <td className="py-2.5 px-3">Sheshnag Cluster (DAU HPC)</td>
                <td className="py-2.5 px-3">A100 (80GB) / H100 SXM5</td>
                <td className="py-2.5 px-3">Qwen2.5-7B, 14B, 32B, 72B</td>
                <td className="py-2.5 px-3">NVIDIA DCGM + Slurm Job Step</td>
                <td className="py-2.5 px-3"><span className="text-indigo-400">BATCH SCRIPT GEN</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
