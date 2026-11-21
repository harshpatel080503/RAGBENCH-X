import React, { useEffect, useState } from 'react';
import { Activity, Cpu, HardDrive, ShieldCheck, Zap } from 'lucide-react';
import { api } from '../../services/api';
import { LiveResources, SystemCapabilities } from '../../types';

interface HeaderProps {
  demoMode: boolean;
  setDemoMode: (val: boolean) => void;
}

export const Header: React.FC<HeaderProps> = ({ demoMode, setDemoMode }) => {
  const [capabilities, setCapabilities] = useState<SystemCapabilities | null>(null);
  const [live, setLive] = useState<LiveResources | null>(null);
  const [backendOnline, setBackendOnline] = useState<boolean>(true);

  useEffect(() => {
    api.getCapabilities()
      .then((data) => {
        setCapabilities(data);
        setBackendOnline(true);
      })
      .catch(() => setBackendOnline(false));

    const interval = setInterval(() => {
      api.getLiveResources()
        .then((res) => {
          setLive(res);
          setBackendOnline(true);
        })
        .catch(() => setBackendOnline(false));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur px-6 flex items-center justify-between sticky top-0 z-50">
      <div className="flex items-center space-x-3">
        <div className="w-8 h-8 rounded-lg bg-sky-600 flex items-center justify-center font-bold text-white shadow-lg shadow-sky-500/20">
          Rx
        </div>
        <div>
          <div className="flex items-center space-x-2">
            <span className="font-bold tracking-tight text-white text-lg">RAGBench-X</span>
            <span className="text-[10px] bg-sky-950 text-sky-400 border border-sky-800 px-1.5 py-0.5 rounded font-mono">
              v1.0.0-PROD
            </span>
          </div>
          <p className="text-[11px] text-slate-400">DS635 ML Systems Engineering • MSc Data Science</p>
        </div>
      </div>

      <div className="flex items-center space-x-4">
        {/* Hardware Status Pills */}
        <div className="hidden lg:flex items-center space-x-2 text-xs">
          <div className="bg-slate-800/80 border border-slate-700/60 px-2.5 py-1 rounded-full flex items-center space-x-1.5">
            <Cpu className="w-3.5 h-3.5 text-sky-400" />
            <span className="text-slate-300">GPU:</span>
            <span className="font-mono text-white font-medium">GTX 1650 Ti (4GB)</span>
            {live && (
              <span className="text-emerald-400 font-mono ml-1">{live.power_watts.toFixed(0)}W</span>
            )}
          </div>

          <div className="bg-slate-800/80 border border-slate-700/60 px-2.5 py-1 rounded-full flex items-center space-x-1.5">
            <HardDrive className="w-3.5 h-3.5 text-indigo-400" />
            <span className="text-slate-300">Engine:</span>
            <span className="text-slate-100 font-medium">Ollama & Native</span>
          </div>

          <div className="bg-slate-800/80 border border-slate-700/60 px-2.5 py-1 rounded-full flex items-center space-x-1.5">
            <span className={`w-2 h-2 rounded-full ${backendOnline ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'}`} />
            <span className="text-slate-300">{backendOnline ? 'API Connected' : 'Offline'}</span>
          </div>
        </div>

        {/* Demo Mode Toggle */}
        <div className="flex items-center space-x-2 bg-slate-800 border border-slate-700 p-1 rounded-lg">
          <button
            onClick={() => setDemoMode(!demoMode)}
            className={`px-2.5 py-1 text-xs rounded font-medium transition-colors ${
              demoMode
                ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
                : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
            }`}
          >
            {demoMode ? 'Demo Mode Active' : 'Real Hardware Run'}
          </button>
        </div>
      </div>
    </header>
  );
};
