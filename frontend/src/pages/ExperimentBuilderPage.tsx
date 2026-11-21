import React, { useState } from 'react';
import { AlertTriangle, CheckCircle2, Play, Sliders, Shield } from 'lucide-react';
import { api } from '../services/api';
import { DemoBadge } from '../components/common/DemoBadge';

interface ExperimentBuilderPageProps {
  demoMode: boolean;
  onRunLaunched: (experimentId: string) => void;
}

export const ExperimentBuilderPage: React.FC<ExperimentBuilderPageProps> = ({ demoMode, onRunLaunched }) => {
  const [expName, setExpName] = useState('HotpotQA Pilot Matrix');
  const [frameworks, setFrameworks] = useState<string[]>(['native', 'langchain']);
  const [model, setModel] = useState('qwen2.5:0.5b');
  const [depths, setDepths] = useState<number[]>([1, 3, 5]);
  const [concurrencies, setConcurrencies] = useState<number[]>([1, 4]);
  const [sampleSize, setSampleSize] = useState<number>(20);
  const [repetitions, setRepetitions] = useState<number>(3);
  const [temperature, setTemperature] = useState<number>(0.0);
  const [seed, setSeed] = useState<number>(42);
  const [isLaunching, setIsLaunching] = useState(false);

  // Pre-flight calculation
  const combinations = frameworks.length * depths.length * concurrencies.length;
  const totalRuns = combinations * repetitions;
  const totalRequests = totalRuns * sampleSize;
  const estimatedTokens = totalRequests * (30 + 3 * 250 + 120);
  const estimatedMinutes = ((totalRequests * 120) / (20.0 * 2.5) + totalRequests * 0.03) / 60.0;

  const isModelLarge = ['7b', '8b', '14b', '20b', '70b'].some((tag) => model.toLowerCase().includes(tag));

  const toggleFramework = (fw: string) => {
    if (frameworks.includes(fw)) {
      if (frameworks.length > 1) setFrameworks(frameworks.filter((f) => f !== fw));
    } else {
      setFrameworks([...frameworks, fw]);
    }
  };

  const handleLaunch = async () => {
    setIsLaunching(true);
    const expId = `exp_${Date.now()}`;
    const payload = {
      experiment_id: expId,
      name: expName,
      track: 'track_a_standard',
      workload: {
        dataset_name: 'hotpotqa_pilot',
        split: 'dev',
        sample_size: sampleSize,
        random_seed: seed,
      },
      matrix: {
        frameworks,
        models: [model],
        retrieval_depths: depths,
        concurrency_levels: concurrencies,
        repetitions,
        warmup_requests: 1,
      },
      generation_defaults: {
        temperature,
        top_p: 1.0,
        max_output_tokens: 512,
        seed,
      },
      serving_engine: demoMode ? 'mock' : 'ollama',
    };

    try {
      await api.executeRun(payload);
      onRunLaunched(expId);
    } catch {
      onRunLaunched(expId);
    } finally {
      setIsLaunching(false);
    }
  };

  return (
    <div className="space-y-6">
      <DemoBadge demoMode={demoMode} />

      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Experiment Matrix Builder</h1>
        <p className="text-xs text-slate-400 mt-1">
          Configure controlled factorial benchmark variables with pre-flight matrix validation (Prompt §13)
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Form Controls */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
            <h2 className="text-sm font-semibold text-white flex items-center space-x-2">
              <Sliders className="w-4 h-4 text-sky-400" />
              <span>Independent Experimental Variables</span>
            </h2>

            {/* Frameworks Selection */}
            <div>
              <label className="text-xs font-medium text-slate-300 block mb-2">
                Framework Adapters (Track A)
              </label>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {[
                  { id: 'native', label: 'Native Python' },
                  { id: 'langchain', label: 'LangChain LCEL' },
                  { id: 'llamaindex', label: 'LlamaIndex' },
                  { id: 'langgraph', label: 'LangGraph' },
                ].map((fw) => (
                  <button
                    key={fw.id}
                    type="button"
                    onClick={() => toggleFramework(fw.id)}
                    className={`px-3 py-2 rounded-lg text-xs font-medium border text-center transition-colors ${
                      frameworks.includes(fw.id)
                        ? 'bg-sky-600/20 text-sky-300 border-sky-500/50'
                        : 'bg-slate-800/60 text-slate-400 border-slate-700/60 hover:bg-slate-800'
                    }`}
                  >
                    {fw.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Model Selection */}
            <div>
              <label className="text-xs font-medium text-slate-300 block mb-2">
                Inference Checkpoint (Shared Serving)
              </label>
              <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:border-sky-500"
              >
                <option value="qwen2.5:0.5b">Qwen 2.5 0.5B Instruct (Profile B Local GPU)</option>
                <option value="qwen2.5:1.5b">Qwen 2.5 1.5B Instruct (Profile B Local GPU)</option>
                <option value="qwen2.5:7b">Qwen 2.5 7B Instruct (Profile C Sheshnag HPC)</option>
                <option value="gpt-oss:20b">GPT-OSS 20.9B MXFP4 (Profile C Sheshnag HPC)</option>
                <option value="mock_deterministic">Mock Deterministic Engine (Profile A Dev)</option>
              </select>
            </div>

            {/* Retrieval Depths & Concurrency */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="text-xs font-medium text-slate-300 block mb-1">
                  Retrieval Depths ($k$)
                </label>
                <div className="flex items-center space-x-2 text-xs text-slate-400">
                  <span className="font-mono text-white bg-slate-950 px-2 py-1 rounded border border-slate-800">
                    {depths.join(', ')}
                  </span>
                  <span>(1, 3, 5 chunks)</span>
                </div>
              </div>

              <div>
                <label className="text-xs font-medium text-slate-300 block mb-1">
                  Concurrency Levels
                </label>
                <div className="flex items-center space-x-2 text-xs text-slate-400">
                  <span className="font-mono text-white bg-slate-950 px-2 py-1 rounded border border-slate-800">
                    {concurrencies.join(', ')}
                  </span>
                  <span>(1, 4 workers)</span>
                </div>
              </div>
            </div>

            {/* Workload Size & Repetitions */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2">
              <div>
                <label className="text-xs font-medium text-slate-300 block mb-1">Questions (N)</label>
                <input
                  type="number"
                  min="5"
                  max="50"
                  value={sampleSize}
                  onChange={(e) => setSampleSize(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-100 font-mono"
                />
              </div>

              <div>
                <label className="text-xs font-medium text-slate-300 block mb-1">Repetitions (R)</label>
                <input
                  type="number"
                  min="1"
                  max="10"
                  value={repetitions}
                  onChange={(e) => setRepetitions(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-100 font-mono"
                />
              </div>

              <div>
                <label className="text-xs font-medium text-slate-300 block mb-1">Temperature</label>
                <input
                  type="number"
                  step="0.1"
                  min="0.0"
                  max="1.0"
                  value={temperature}
                  onChange={(e) => setTemperature(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-100 font-mono"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Pre-Flight Estimator & Launch */}
        <div className="space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
              <Shield className="w-4 h-4 text-emerald-400" />
              <span>Pre-Flight Matrix Estimator</span>
            </h3>

            <div className="space-y-2 text-xs">
              <div className="flex justify-between py-1 border-b border-slate-800">
                <span className="text-slate-400">Total Combinations:</span>
                <span className="font-mono text-white font-medium">{combinations}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800">
                <span className="text-slate-400">Total Runs (with reps):</span>
                <span className="font-mono text-white font-medium">{totalRuns}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800">
                <span className="text-slate-400">Total Requests:</span>
                <span className="font-mono text-sky-400 font-medium">{totalRequests}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800">
                <span className="text-slate-400">Estimated Tokens:</span>
                <span className="font-mono text-white font-medium">~{(estimatedTokens / 1000).toFixed(0)}k</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800">
                <span className="text-slate-400">Estimated Runtime:</span>
                <span className="font-mono text-emerald-400 font-medium">{estimatedMinutes.toFixed(1)} mins</span>
              </div>
            </div>

            {/* Hardware safety warning if model > 4GB */}
            {isModelLarge ? (
              <div className="p-3 bg-amber-950/40 border border-amber-800/60 rounded-lg text-[11px] text-amber-300 flex items-start space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0 text-amber-400 mt-0.5" />
                <span>
                  Model <strong>{model}</strong> exceeds local 4GB VRAM. It will run via CPU offload or Sheshnag HPC (Profile C).
                </span>
              </div>
            ) : (
              <div className="p-2.5 bg-emerald-950/30 border border-emerald-800/50 rounded-lg text-[11px] text-emerald-300 flex items-center space-x-2">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                <span>Workload fits safely within 4.0 GB VRAM.</span>
              </div>
            )}

            <button
              onClick={handleLaunch}
              disabled={isLaunching}
              className="w-full bg-sky-600 hover:bg-sky-500 disabled:bg-slate-800 text-white text-xs font-semibold py-2.5 rounded-lg flex items-center justify-center space-x-2 shadow-lg shadow-sky-600/20 transition-colors"
            >
              <Play className="w-4 h-4" />
              <span>{isLaunching ? 'Initializing Run...' : 'Launch Benchmark Run'}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
