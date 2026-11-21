import React from 'react';
import {
  LayoutDashboard,
  FlaskConical,
  Activity,
  History,
  GitCompare,
  Box,
  Layers,
  Gauge,
  Cpu,
  Zap,
  Bot,
  BarChart3,
  Compass,
  FileSearch,
  FileSpreadsheet,
  Settings,
} from 'lucide-react';

interface SidebarProps {
  activePage: string;
  setActivePage: (page: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ activePage, setActivePage }) => {
  const navSections = [
    {
      title: 'Operations',
      items: [
        { id: 'overview', label: 'Overview', icon: LayoutDashboard },
        { id: 'builder', label: 'Experiment Builder', icon: FlaskConical },
        { id: 'monitor', label: 'Run Monitor', icon: Activity },
        { id: 'history', label: 'Experiment History', icon: History },
      ],
    },
    {
      title: 'Comparative Analysis',
      items: [
        { id: 'frameworks', label: 'Framework Comparison', icon: GitCompare },
        { id: 'models', label: 'Model Comparison', icon: Box },
        { id: 'retrieval', label: 'Retrieval Analysis', icon: Layers },
        { id: 'latency', label: 'Latency & Throughput', icon: Gauge },
      ],
    },
    {
      title: 'Systems & Energy',
      items: [
        { id: 'hardware', label: 'Hardware Telemetry', icon: Cpu },
        { id: 'energy', label: 'Energy, Carbon & Cost', icon: Zap },
      ],
    },
    {
      title: 'Advanced Research',
      items: [
        { id: 'agentic', label: 'Agentic AI Analysis', icon: Bot },
        { id: 'statistics', label: 'Statistical Analysis', icon: BarChart3 },
        { id: 'pareto', label: 'Pareto Explorer', icon: Compass },
      ],
    },
    {
      title: 'Inspection & Export',
      items: [
        { id: 'traces', label: 'Trace Explorer', icon: FileSearch },
        { id: 'reports', label: 'Reports & Export', icon: FileSpreadsheet },
        { id: 'settings', label: 'Settings & Reproducibility', icon: Settings },
      ],
    },
  ];

  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-950 p-4 flex flex-col justify-between shrink-0 h-[calc(100vh-4rem)] overflow-y-auto">
      <div className="space-y-6">
        {navSections.map((sec, idx) => (
          <div key={idx}>
            <h3 className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-2 px-2">
              {sec.title}
            </h3>
            <div className="space-y-0.5">
              {sec.items.map((item) => {
                const Icon = item.icon;
                const isActive = activePage === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => setActivePage(item.id)}
                    className={`w-full flex items-center space-x-2.5 px-2.5 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                      isActive
                        ? 'bg-sky-600/15 text-sky-400 border border-sky-500/30'
                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
                    }`}
                  >
                    <Icon className={`w-4 h-4 ${isActive ? 'text-sky-400' : 'text-slate-400'}`} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      <div className="p-3 bg-slate-900 border border-slate-800 rounded-lg text-xs">
        <p className="font-semibold text-white">Course Evaluation</p>
        <p className="text-slate-400 text-[11px] mt-0.5">DS635 ML System Engineering</p>
        <div className="mt-2 text-[10px] text-sky-400 font-mono">Dhirubhai Ambani Univ.</div>
      </div>
    </aside>
  );
};
