import React, { useState } from 'react';
import { Zap, DollarSign, Globe, Scale, TrendingUp, HelpCircle } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';

interface EnergyCostPageProps {
  demoMode: boolean;
}

export const EnergyCostPage: React.FC<EnergyCostPageProps> = ({ demoMode }) => {
  const [gridRegion, setGridRegion] = useState<'india' | 'us' | 'eu'>('india');
  const [pue, setPue] = useState<number>(1.2);

  // Carbon intensity in gCO2e per kWh
  const carbonFactors = {
    india: 708, // India Grid average
    us: 385,    // US EPA average
    eu: 255,    // EU-27 average
  };

  const carbonIntensity = carbonFactors[gridRegion] * pue;

  const frameworkEnergyData = [
    { name: 'Native Python', joules_per_req: 4.8, useful_ans_pct: 82.4, joules_per_useful: 5.82, cost_per_1k: 0.0042, gco2_per_1k: 0.95 },
    { name: 'LangChain LCEL', joules_per_req: 5.3, useful_ans_pct: 81.9, joules_per_useful: 6.47, cost_per_1k: 0.0049, gco2_per_1k: 1.05 },
    { name: 'LlamaIndex', joules_per_req: 5.1, useful_ans_pct: 82.1, joules_per_useful: 6.21, cost_per_1k: 0.0046, gco2_per_1k: 1.01 },
    { name: 'LangGraph (Track A)', joules_per_req: 5.5, useful_ans_pct: 82.0, joules_per_useful: 6.70, cost_per_1k: 0.0051, gco2_per_1k: 1.09 },
    { name: 'LangGraph Agent (Track B)', joules_per_req: 16.2, useful_ans_pct: 94.2, joules_per_useful: 17.20, cost_per_1k: 0.0168, gco2_per_1k: 3.22 },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Energy Consumption, Carbon &amp; Cost Analysis</h1>
          <p className="text-xs text-slate-400 mt-1">
            Trapezoidal numerical power integration (E = ∫ P(t) dt), operational carbon footprint (gCO₂e), and dollar cost modeling
          </p>
        </div>
        <div className="flex items-center space-x-3 text-xs bg-slate-900 border border-slate-800 rounded-lg p-2">
          <span className="text-slate-400">Grid Carbon Region:</span>
          <select
            value={gridRegion}
            onChange={(e) => setGridRegion(e.target.value as any)}
            className="bg-slate-950 border border-slate-700 text-white rounded px-2 py-1 text-xs focus:outline-none focus:border-sky-500"
          >
            <option value="india">India (708 gCO2/kWh)</option>
            <option value="us">US National (385 gCO2/kWh)</option>
            <option value="eu">EU Grid (255 gCO2/kWh)</option>
          </select>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Baseline Energy / Req"
          value="4.8"
          unit="Joules"
          icon={Zap}
          delta="Native Python baseline"
          deltaType="positive"
        />
        <MetricCard
          title="Joules / Useful Answer"
          value="5.82"
          unit="J / answer"
          icon={Scale}
          delta="Accuracy-penalized energy"
          deltaType="neutral"
        />
        <MetricCard
          title="Operational Carbon"
          value={(4.8 * (carbonIntensity / 3600000) * 1000).toFixed(3)}
          unit="mg CO2e / req"
          icon={Globe}
          delta={`PUE ${pue} × ${gridRegion.toUpperCase()}`}
          deltaType="neutral"
        />
        <MetricCard
          title="Marginal Agent Energy Tax"
          value="+237"
          unit="%"
          icon={TrendingUp}
          delta="Agentic vs Standard RAG"
          deltaType="negative"
        />
      </div>

      {/* Scientific Formula Explainer */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h2 className="text-sm font-semibold text-white flex items-center space-x-2">
          <Zap className="w-4 h-4 text-amber-400" />
          <span>Trapezoidal Power Integration & Carbon Methodology</span>
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs font-mono bg-slate-950 p-4 rounded-lg border border-slate-800/80">
          <div className="space-y-1">
            <span className="text-slate-400 font-sans text-[11px] block">1. Total Energy (Joules)</span>
            <div className="text-sky-300">E = ∑ ½(P_i + P_i+1) · Δt_i</div>
            <p className="text-[10px] text-slate-400 font-sans mt-1">Discrete integration over 1 Hz NVML telemetry readings during the query span.</p>
          </div>
          <div className="space-y-1">
            <span className="text-slate-400 font-sans text-[11px] block">2. Useful Answer Energy</span>
            <div className="text-emerald-300">E_useful = E_total / Accuracy</div>
            <p className="text-[10px] text-slate-400 font-sans mt-1">Penalizes configurations that produce fast or cheap answers that hallucinate.</p>
          </div>
          <div className="space-y-1">
            <span className="text-slate-400 font-sans text-[11px] block">3. Operational Carbon (gCO2e)</span>
            <div className="text-purple-300">C = (E_kWh · I_grid) · PUE</div>
            <p className="text-[10px] text-slate-400 font-sans mt-1">Grid carbon factor times Data Center Power Usage Effectiveness (PUE).</p>
          </div>
        </div>
      </div>

      {/* Comparison Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white">Comparative Energy, Carbon & Cost Table</h2>
          <span className="text-[11px] text-slate-400 font-mono">Workload: HotpotQA Pilot (50 questions, Top-K=5)</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="text-[11px] text-slate-400 border-b border-slate-800 bg-slate-950/50">
              <tr>
                <th className="py-2.5 px-3">Framework / Track</th>
                <th className="py-2.5 px-3 text-right">Energy / Req (J)</th>
                <th className="py-2.5 px-3 text-right">Useful Ans (%)</th>
                <th className="py-2.5 px-3 text-right">J / Useful Ans</th>
                <th className="py-2.5 px-3 text-right">gCO2e / 1k Queries</th>
                <th className="py-2.5 px-3 text-right">Cost / 1k Queries ($)</th>
                <th className="py-2.5 px-3 text-right">Energy Overhead</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
              {frameworkEnergyData.map((row, idx) => {
                const overhead = (((row.joules_per_req - 4.8) / 4.8) * 100).toFixed(1);
                return (
                  <tr key={idx} className={row.name.includes('Agent') ? 'bg-purple-950/15' : ''}>
                    <td className="py-2.5 px-3 font-semibold text-white">{row.name}</td>
                    <td className="py-2.5 px-3 text-right text-sky-400">{row.joules_per_req.toFixed(2)}</td>
                    <td className="py-2.5 px-3 text-right text-emerald-400">{row.useful_ans_pct.toFixed(1)}%</td>
                    <td className="py-2.5 px-3 text-right text-amber-400">{row.joules_per_useful.toFixed(2)}</td>
                    <td className="py-2.5 px-3 text-right text-slate-300">{row.gco2_per_1k.toFixed(2)}</td>
                    <td className="py-2.5 px-3 text-right text-slate-300">${row.cost_per_1k.toFixed(4)}</td>
                    <td className="py-2.5 px-3 text-right">
                      {row.name.includes('Native') ? (
                        <span className="text-slate-400">Baseline (0%)</span>
                      ) : (
                        <span className={Number(overhead) > 100 ? 'text-purple-400 font-bold' : 'text-amber-400'}>
                          +{overhead}%
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
