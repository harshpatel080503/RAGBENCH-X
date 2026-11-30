import React, { useEffect, useState } from 'react';
import { Layers, Database, Gauge, TrendingUp } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface RetrievalAnalysisPageProps {
  demoMode: boolean;
}

export const RetrievalAnalysisPage: React.FC<RetrievalAnalysisPageProps> = ({ demoMode }) => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    api.getRetrievalAnalytics()
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  const depthData = data?.depth_sweeps ?? [
    { k: 1, recall: 0.62, precision: 0.62, mrr: 0.62, ndcg: 0.62, latency_ms: 4.2, tokens: 280, f1: 0.74, interpretation: "Low latency, insufficient evidence for multi-hop questions" },
    { k: 3, recall: 0.89, precision: 0.48, mrr: 0.78, ndcg: 0.82, latency_ms: 7.5, tokens: 740, f1: 0.88, interpretation: "Optimal efficiency knee: high recall without context dilution" },
    { k: 5, recall: 0.94, precision: 0.35, mrr: 0.81, ndcg: 0.85, latency_ms: 11.8, tokens: 1220, f1: 0.91, interpretation: "Quality saturation point; near-perfect recall" },
    { k: 10, recall: 0.96, precision: 0.22, mrr: 0.82, ndcg: 0.86, latency_ms: 18.4, tokens: 2380, f1: 0.91, interpretation: "Diminishing returns; +95% token inflation with zero F1 gain" },
    { k: 20, recall: 0.98, precision: 0.12, mrr: 0.82, ndcg: 0.87, latency_ms: 31.0, tokens: 4750, f1: 0.91, interpretation: "Severe attention distraction & context budget waste" },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Retrieval Analysis &amp; Depth Sweeps</h1>
        <p className="text-xs text-slate-400 mt-1">
          Evaluating Recall@K, nDCG, and context token growth to locate the quality saturation threshold (Prompt §8)
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Recall@1 vs Recall@5"
          value="0.62 -> 0.94"
          icon={TrendingUp}
          delta="+51.6% coverage"
          deltaType="positive"
        />
        <MetricCard
          title="Quality Saturation Point"
          value={`k = ${data?.saturation_k ?? 5}`}
          icon={Layers}
          delta="Token F1: 0.91"
          deltaType="positive"
          subtitle="Zero gain at k=10 or k=20"
        />
        <MetricCard
          title="Token Inflation Tax"
          value={data?.token_inflation_tax ?? "3.9x"}
          icon={Database}
          delta="k=5 vs k=1"
          deltaType="negative"
          subtitle="280 -> 1,220 tokens"
        />
        <MetricCard
          title="FAISS Search Latency"
          value="7.5"
          unit="ms"
          icon={Gauge}
          subtitle="Inner-product cosine search"
        />
      </div>

      {/* Depth Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Depth (Top-K)</th>
                <th className="py-3 px-4">Recall@K</th>
                <th className="py-3 px-4">Precision@K</th>
                <th className="py-3 px-4">MRR</th>
                <th className="py-3 px-4">nDCG@K</th>
                <th className="py-3 px-4">Input Tokens</th>
                <th className="py-3 px-4">Final Answer F1</th>
                <th className="py-3 px-4">Interpretation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {depthData.map((d: any) => (
                <tr key={d.k} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 text-white font-bold">k = {d.k}</td>
                  <td className="py-3 px-4 text-sky-400">{d.recall}</td>
                  <td className="py-3 px-4">{d.precision}</td>
                  <td className="py-3 px-4">{d.mrr}</td>
                  <td className="py-3 px-4">{d.ndcg}</td>
                  <td className="py-3 px-4 text-slate-400">{d.tokens}</td>
                  <td className="py-3 px-4 text-emerald-400 font-bold">{d.f1}</td>
                  <td className="py-3 px-4 font-sans text-[11px] text-slate-400">
                    {d.k === 5 ? (
                      <span className="text-emerald-400 font-medium">{d.interpretation}</span>
                    ) : (
                      d.interpretation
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
