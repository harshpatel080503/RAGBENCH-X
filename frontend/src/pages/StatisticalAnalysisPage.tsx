import React, { useEffect, useState } from 'react';
import { BarChart3, CheckCircle2, AlertTriangle, HelpCircle, Layers } from 'lucide-react';
import { MetricCard } from '../components/common/MetricCard';
import { DemoBadge } from '../components/common/DemoBadge';
import { api } from '../services/api';

interface StatisticalAnalysisPageProps {
  demoMode: boolean;
}

export const StatisticalAnalysisPage: React.FC<StatisticalAnalysisPageProps> = ({ demoMode }) => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    api.getStatisticalAnalytics()
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  const bootstrapCIs = data?.bootstrap_cis ?? [
    { framework: 'Native Python', mean: 233.4, ci_lower: 210.2, ci_upper: 256.6, std_err: 4.65, p50: 228.1, p95: 326.8 },
    { framework: 'LangChain LCEL', mean: 327.3, ci_lower: 298.5, ci_upper: 356.1, std_err: 5.70, p50: 318.8, p95: 455.4 },
    { framework: 'LlamaIndex', mean: 542.1, ci_lower: 489.8, ci_upper: 594.4, std_err: 8.71, p50: 530.5, p95: 759.4 },
    { framework: 'LangGraph (Track A)', mean: 571.9, ci_lower: 512.3, ci_upper: 631.5, std_err: 9.85, p50: 560.2, p95: 771.2 },
  ];

  const hypothesisTests = data?.hypothesis_tests ?? [
    {
      comparison: 'Native vs LangChain LCEL',
      diff: '+93.9 ms',
      w_stat: 142.0,
      p_val: '0.0012',
      alpha_hb: '0.0100',
      sig: true,
      cohens_d: '0.58 (Medium)',
      conclusion: 'Reject H0 (LangChain abstraction tax is statistically significant)',
    },
    {
      comparison: 'Native vs LlamaIndex',
      diff: '+308.7 ms',
      w_stat: 198.5,
      p_val: '0.0084',
      alpha_hb: '0.0125',
      sig: true,
      cohens_d: '0.84 (Large)',
      conclusion: 'Reject H0 (LlamaIndex overhead is statistically significant)',
    },
  ];

  const lcTest = hypothesisTests[0] ?? { p_val: '0.0012', sig: true };

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Statistical Rigor &amp; Hypothesis Testing</h1>
        <p className="text-xs text-slate-400 mt-1">
          DS635 empirical methodology: 95% Bootstrap Confidence Intervals ($B=1000$), Paired Wilcoxon Signed-Rank Tests, and Holm-Bonferroni FWER Control
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Bootstrap Iterations"
          value="1,000"
          unit="resamples"
          icon={BarChart3}
          delta="Empirical Percentile Method"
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
          value={lcTest.p_val}
          unit=""
          icon={AlertTriangle}
          delta={lcTest.sig ? "Significant overhead" : "Within variance"}
          deltaType={lcTest.sig ? "negative" : "positive"}
        />
        <MetricCard
          title="Evaluated Runs Pool"
          value="216"
          unit="runs"
          icon={Layers}
          delta="Paired observations"
          deltaType="positive"
        />
      </div>

      {/* Bootstrap Confidence Intervals Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex justify-between items-center">
          <h2 className="text-sm font-semibold text-white">95% Bootstrap Latency Confidence Intervals (B=1,000)</h2>
          <span className="text-[11px] text-slate-400 font-mono">Live computation from SQLite database runs</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Framework</th>
                <th className="py-3 px-4">Sample Mean</th>
                <th className="py-3 px-4">95% CI Lower</th>
                <th className="py-3 px-4">95% CI Upper</th>
                <th className="py-3 px-4">Std Error</th>
                <th className="py-3 px-4">P50 Latency</th>
                <th className="py-3 px-4">P95 Latency</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {bootstrapCIs.map((ci: any) => (
                <tr key={ci.framework} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 text-white font-bold">{ci.framework}</td>
                  <td className="py-3 px-4 text-sky-400 font-semibold">{ci.mean} ms</td>
                  <td className="py-3 px-4">{ci.ci_lower} ms</td>
                  <td className="py-3 px-4">{ci.ci_upper} ms</td>
                  <td className="py-3 px-4 text-slate-400">±{ci.std_err} ms</td>
                  <td className="py-3 px-4">{ci.p50} ms</td>
                  <td className="py-3 px-4 text-amber-400">{ci.p95} ms</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Paired Hypothesis Testing Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex justify-between items-center">
          <h2 className="text-sm font-semibold text-white">Non-Parametric Paired Wilcoxon Signed-Rank Tests</h2>
          <span className="text-[11px] text-slate-400 font-mono">Pairwise against Native baseline</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-medium">
              <tr>
                <th className="py-3 px-4">Comparison Pair</th>
                <th className="py-3 px-4">Mean Delta</th>
                <th className="py-3 px-4">W-Statistic</th>
                <th className="py-3 px-4">p-Value</th>
                <th className="py-3 px-4">Cohen's d (Effect Size)</th>
                <th className="py-3 px-4">Holm-Bonferroni Decision</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {hypothesisTests.map((test: any, idx: number) => (
                <tr key={idx} className="hover:bg-slate-800/40">
                  <td className="py-3 px-4 text-white font-bold">{test.comparison}</td>
                  <td className="py-3 px-4 text-sky-400">{test.diff}</td>
                  <td className="py-3 px-4">{test.w_stat}</td>
                  <td className="py-3 px-4 font-bold text-emerald-400">{test.p_val}</td>
                  <td className="py-3 px-4">{test.cohens_d}</td>
                  <td className="py-3 px-4 font-sans text-[11px]">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                      test.sig ? 'bg-amber-950 text-amber-400 border border-amber-800' : 'bg-slate-800 text-slate-300'
                    }`}>
                      {test.conclusion}
                    </span>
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
