import React, { useEffect, useState } from 'react';
import { Zap, DollarSign, Globe, Scale, TrendingUp, HelpCircle } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface EnergyCostPageProps {
  demoMode: boolean;
}

export const EnergyCostPage: React.FC<EnergyCostPageProps> = ({ demoMode }) => {
  const [gridRegion, setGridRegion] = useState<'india' | 'us' | 'eu'>('india');
  const [pue, setPue] = useState<number>(1.2);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    setLoading(true);
    api.getEnergyAnalytics(gridRegion, pue)
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, [gridRegion, pue]);

  const frameworks = data?.frameworks ?? [
    { framework: 'native', joules_per_req: 4.8, useful_ans_pct: 82.4, joules_per_useful: 5.82, cost_per_1k: 0.0042, gco2_per_1k: 0.95 },
    { framework: 'langchain', joules_per_req: 5.3, useful_ans_pct: 81.9, joules_per_useful: 6.47, cost_per_1k: 0.0049, gco2_per_1k: 1.05 },
    { framework: 'llamaindex', joules_per_req: 5.1, useful_ans_pct: 82.1, joules_per_useful: 6.21, cost_per_1k: 0.0046, gco2_per_1k: 1.01 },
    { framework: 'langgraph', joules_per_req: 5.5, useful_ans_pct: 82.0, joules_per_useful: 6.70, cost_per_1k: 0.0051, gco2_per_1k: 1.09 },
  ];

  const nativeData = frameworks.find((f: any) => f.framework === 'native') || frameworks[0];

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
          value={nativeData.joules_per_req.toFixed(1)}
          unit="Joules"
          icon={Zap}
          delta="Native Python baseline"
          deltaType="positive"
        />
        <MetricCard
          title="Joules / Useful Answer"
          value={nativeData.joules_per_useful.toFixed(2)}
          unit="J / answer"
          icon={Scale}
          delta="Accuracy-penalized energy"
          deltaType="neutral"
        />
        <MetricCard
          title="Operational Carbon"
          value={nativeData.gco2_per_1k.toFixed(3)}
          unit="g CO2e / 1k req"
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

      {/* Numerical Energy Matrix */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex justify-between items-center">
          <h2 className="text-sm font-semibold text-white">Green AI &amp; Carbon Accounting Matrix</h2>
          <span className="text-[11px] text-slate-400 font-mono">Intensity: {data?.effective_carbon_intensity_g_kwh ?? 849.6} gCO2e/kWh</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Framework / Architecture</th>
                <th className="py-3 px-4">Energy / Request</th>
                <th className="py-3 px-4">Useful Answer Quality</th>
                <th className="py-3 px-4">Joules / Useful Answer</th>
                <th className="py-3 px-4">Cost / 1,000 Queries</th>
                <th className="py-3 px-4">Carbon Footprint</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
              {frameworks.map((fw: any) => (
                <tr key={fw.framework} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 text-white font-bold capitalize">{fw.framework}</td>
                  <td className="py-3 px-4 text-sky-400">{fw.joules_per_req} J</td>
                  <td className="py-3 px-4 text-emerald-400">{fw.useful_ans_pct}%</td>
                  <td className="py-3 px-4">{fw.joules_per_useful} J</td>
                  <td className="py-3 px-4 text-slate-300">${fw.cost_per_1k.toFixed(4)}</td>
                  <td className="py-3 px-4 text-amber-400 font-semibold">{fw.gco2_per_1k} g CO2e</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
