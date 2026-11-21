import React from 'react';
import { Gauge, Activity, Clock, Zap, AlertTriangle } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';

interface LatencyThroughputPageProps {
  demoMode: boolean;
}

export const LatencyThroughputPage: React.FC<LatencyThroughputPageProps> = ({ demoMode }) => {
  const concurrencyCurves = [
    { concurrency: 1, throughput: 18.2, p50: 95.0, p95: 118.0, p99: 135.0, queue_ms: 0.0 },
    { concurrency: 4, throughput: 38.5, p50: 110.0, p95: 145.0, p99: 172.0, queue_ms: 8.5 },
    { concurrency: 16, throughput: 44.2, p50: 180.0, p95: 290.0, p99: 380.0, queue_ms: 45.0 },
    { concurrency: 32, throughput: 45.0, p50: 340.0, p95: 610.0, p99: 820.0, queue_ms: 180.0 },
    { concurrency: 64, throughput: 45.1, p50: 680.0, p95: 1250.0, p99: 1840.0, queue_ms: 480.0 },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Latency & Throughput Scaling</h1>
        <p className="text-xs text-slate-400 mt-1">
          Characterizing Little's Law, queueing saturation, and tail latency explosion across concurrency schedules (DS635 Module 3)
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Peak Throughput Saturation"
          value="45.0"
          unit="req/s"
          icon={Activity}
          delta="Saturates at C=16"
          deltaType="neutral"
        />
        <MetricCard
          title="P50 Latency (C=1)"
          value="95.0"
          unit="ms"
          icon={Clock}
          delta="Optimal interactivity"
          deltaType="positive"
        />
        <MetricCard
          title="P95 Latency Blowup (C=64)"
          value="1,250"
          unit="ms"
          icon={AlertTriangle}
          delta="10.6x explosion"
          deltaType="negative"
          subtitle="Queue delay dominates"
        />
        <MetricCard
          title="TTFT vs TPOT"
          value="35% / 65%"
          icon={Zap}
          subtitle="Prefill vs Decode ratio"
        />
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <h2 className="text-sm font-semibold text-white">Concurrency Scaling & Saturation Curve</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Concurrency Level</th>
                <th className="py-3 px-4">Throughput (Req/s)</th>
                <th className="py-3 px-4">p50 Latency</th>
                <th className="py-3 px-4">p95 Latency</th>
                <th className="py-3 px-4">p99 Latency</th>
                <th className="py-3 px-4">Server Queue Delay</th>
                <th className="py-3 px-4">System State</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {concurrencyCurves.map((c) => (
                <tr key={c.concurrency} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 text-white font-bold">{c.concurrency} concurrent</td>
                  <td className="py-3 px-4 text-sky-400 font-bold">{c.throughput}</td>
                  <td className="py-3 px-4">{c.p50} ms</td>
                  <td className="py-3 px-4 text-amber-400">{c.p95} ms</td>
                  <td className="py-3 px-4 text-rose-400">{c.p99} ms</td>
                  <td className="py-3 px-4">{c.queue_ms} ms</td>
                  <td className="py-3 px-4 font-sans text-[11px]">
                    {c.concurrency <= 4 ? (
                      <span className="text-emerald-400 font-semibold">Linear Scaling</span>
                    ) : c.concurrency === 16 ? (
                      <span className="text-amber-400 font-semibold">Throughput Plateau</span>
                    ) : (
                      <span className="text-rose-400 font-semibold">Severe Queue Congestion</span>
                    )}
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
