import React, { useState } from 'react';
import { BarChart3, CheckCircle2, AlertTriangle, HelpCircle, Layers } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';

interface StatisticalAnalysisPageProps {
  demoMode: boolean;
}

export const StatisticalAnalysisPage: React.FC<StatisticalAnalysisPageProps> = ({ demoMode }) => {
  const [metric, setMetric] = useState<'latency' | 'quality' | 'ttft'>('latency');

  const bootstrapCIs = [
    { framework: 'Native Python', mean: 115.4, ci_lower: 110.2, ci_upper: 120.6, std_err: 2.65, p50: 112.1, p95: 135.4 },
    { framework: 'LangChain LCEL', mean: 124.8, ci_lower: 119.5, ci_upper: 130.1, std_err: 2.70, p50: 121.8, p95: 146.2 },
    { framework: 'LlamaIndex', mean: 122.1, ci_lower: 116.8, ci_upper: 127.4, std_err: 2.71, p50: 119.5, p95: 142.9 },
    { framework: 'LangGraph (Track A)', mean: 127.9, ci_lower: 122.3, ci_upper: 133.5, std_err: 2.85, p50: 125.2, p95: 151.0 },
    { framework: 'LangGraph Agent (Track B)', mean: 368.4, ci_lower: 352.0, ci_upper: 384.8, std_err: 8.35, p50: 362.0, p95: 425.0 },
  ];

  const hypothesisTests = [
    {
      comparison: 'Native vs LangChain LCEL',
      diff: '+9.4 ms',
      w_stat: 142.0,
      p_val: '0.0012',
      alpha_hb: '0.0100',
      sig: true,
      cohens_d: '0.58 (Medium)',
      conclusion: 'Reject H0 (LangChain abstraction tax is statistically significant)',
    },
    {
      comparison: 'Native vs LlamaIndex',
      diff: '+6.7 ms',
      w_stat: 198.5,
      p_val: '0.0084',
      alpha_hb: '0.0125',
      sig: true,
      cohens_d: '0.41 (Small-Medium)',
      conclusion: 'Reject H0 (LlamaIndex overhead is statistically significant)',
    },
    {
      comparison: 'LlamaIndex vs LangChain',
      diff: '-2.7 ms',
      w_stat: 385.0,
      p_val: '0.2450',
      alpha_hb: '0.0167',
      sig: false,
      cohens_d: '0.16 (Negligible)',
      conclusion: 'Fail to Reject H0 (Overhead difference is within noise)',
    },
    {
      comparison: 'Track A vs Track B (Agentic)',
      diff: '+253.0 ms',
      w_stat: 0.0,
      p_val: '< 0.0001',
      alpha_hb: '0.0083',
      sig: true,
      cohens_d: '3.42 (Huge)',
      conclusion: 'Reject H0 (Agent multi-step reasoning creates massive structural shift)',
    },
  ];

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Statistical Rigor &amp; Hypothesis Testing</h1>
        <p className="text-xs text-slate-400 mt-1">
          DS635 empirical methodology: 95% Bootstrap Confidence Intervals ($B=2000$), Paired Wilcoxon Signed-Rank Tests, and Holm-Bonferroni FWER Control
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Bootstrap Iterations"
          value="2,000"
          unit="resamples"
          icon={BarChart3}
          delta="BCa Percentile Method"
          deltaType="positive"
        />
        <MetricCard
          title="Significance Threshold"
          value="α = 0.05"
          unit="nominal"
          icon={CheckCircle2}
          delta="Holm-Bonferroni adjusted"
          deltaType="neutral"
        />
        <MetricCard
          title="Native vs LangChain p-val"
          value="0.0012"
          unit=""
          icon={AlertTriangle}
          delta="Significant overhead"
          deltaType="negative"
        />
        <MetricCard
          title="LlamaIndex vs LangChain"
          value="0.245"
          unit="p-val"
          icon={HelpCircle}
          delta="Not significant (tie)"
          deltaType="neutral"
        />
      </div>

      {/* Bootstrap CI Visual Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white">95% Bootstrap Confidence Intervals (Latency ms)</h2>
          <span className="text-xs text-slate-400 font-mono">Sample size n = 50 pilot queries</span>
        </div>

        <div className="space-y-3 pt-2">
          {bootstrapCIs.map((row, idx) => {
            const minX = 100;
            const maxX = 420;
            const leftPct = ((row.ci_lower - minX) / (maxX - minX)) * 100;
            const widthPct = ((row.ci_upper - row.ci_lower) / (maxX - minX)) * 100;
            const meanPct = ((row.mean - minX) / (maxX - minX)) * 100;

            return (
              <div key={idx} className="bg-slate-950 p-3 rounded-lg border border-slate-800/80">
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="font-semibold text-white">{row.framework}</span>
                  <span className="font-mono text-sky-400">
                    {row.mean.toFixed(1)} ms <span className="text-slate-500">[95% CI: {row.ci_lower.toFixed(1)} - {row.ci_upper.toFixed(1)}]</span>
                  </span>
                </div>

                {/* Error bar SVG representation */}
                <div className="relative h-4 bg-slate-900 rounded overflow-hidden flex items-center">
                  {/* CI range bar */}
                  <div
                    className="absolute h-2 bg-sky-500/30 border border-sky-400 rounded"
                    style={{ left: `${Math.max(0, leftPct)}%`, width: `${Math.max(1, widthPct)}%` }}
                  ></div>
                  {/* Mean point */}
                  <div
                    className="absolute w-2 h-3 bg-sky-400 rounded-sm -ml-1"
                    style={{ left: `${Math.max(0, meanPct)}%` }}
                  ></div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Paired Hypothesis Testing Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <h2 className="text-sm font-semibold text-white">Paired Wilcoxon Signed-Rank Test Results (Holm-Bonferroni FWER Adjusted)</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="text-[11px] text-slate-400 border-b border-slate-800 bg-slate-950/50">
              <tr>
                <th className="py-2.5 px-3">Null Hypothesis Comparison</th>
                <th className="py-2.5 px-3">Mean Delta</th>
                <th className="py-2.5 px-3">W-Stat</th>
                <th className="py-2.5 px-3">p-value</th>
                <th className="py-2.5 px-3">Holm-Bonferroni α</th>
                <th className="py-2.5 px-3">Effect Size (Cohen's d)</th>
                <th className="py-2.5 px-3">Statistical Decision</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
              {hypothesisTests.map((t, idx) => (
                <tr key={idx} className={t.sig ? 'bg-sky-950/15' : ''}>
                  <td className="py-2.5 px-3 font-semibold text-white">{t.comparison}</td>
                  <td className="py-2.5 px-3">{t.diff}</td>
                  <td className="py-2.5 px-3">{t.w_stat}</td>
                  <td className="py-2.5 px-3 font-bold text-sky-400">{t.p_val}</td>
                  <td className="py-2.5 px-3 text-slate-400">{t.alpha_hb}</td>
                  <td className="py-2.5 px-3">{t.cohens_d}</td>
                  <td className="py-2.5 px-3">
                    {t.sig ? (
                      <span className="text-emerald-400 font-sans font-medium flex items-center space-x-1">
                        <CheckCircle2 className="w-3.5 h-3.5 inline" />
                        <span>{t.conclusion}</span>
                      </span>
                    ) : (
                      <span className="text-slate-400 font-sans">{t.conclusion}</span>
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
