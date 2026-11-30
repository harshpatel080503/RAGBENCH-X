import React, { useState } from 'react';
import { Header } from './components/layout/Header';
import { Sidebar } from './components/layout/Sidebar';

// 16 Analytics Pages
import { OverviewPage } from './pages/OverviewPage';
import { ExperimentBuilderPage } from './pages/ExperimentBuilderPage';
import { RunMonitorPage } from './pages/RunMonitorPage';
import { HistoryPage } from './pages/HistoryPage';
import { FrameworkComparisonPage } from './pages/FrameworkComparisonPage';
import { ModelComparisonPage } from './pages/ModelComparisonPage';
import { RetrievalAnalysisPage } from './pages/RetrievalAnalysisPage';
import { LatencyThroughputPage } from './pages/LatencyThroughputPage';
import { HardwareMonitoringPage } from './pages/HardwareMonitoringPage';
import { EnergyCostPage } from './pages/EnergyCostPage';
import { AgenticAnalysisPage } from './pages/AgenticAnalysisPage';
import { StatisticalAnalysisPage } from './pages/StatisticalAnalysisPage';
import { ParetoExplorerPage } from './pages/ParetoExplorerPage';
import { TraceExplorerPage } from './pages/TraceExplorerPage';
import { ReportsExportPage } from './pages/ReportsExportPage';
import { SystemSettingsPage } from './pages/SystemSettingsPage';

export const App: React.FC = () => {
  const [activePage, setActivePage] = useState<string>('overview');
  const [demoMode, setDemoMode] = useState<boolean>(true);
  const [activeExperimentId, setActiveExperimentId] = useState<string | null>(null);

  const renderActivePage = () => {
    switch (activePage) {
      case 'overview':
        return <OverviewPage onNavigate={setActivePage} demoMode={demoMode} />;
      case 'builder':
        return (
          <ExperimentBuilderPage
            onRunLaunched={(expId) => {
              setActiveExperimentId(expId);
              setActivePage('monitor');
            }}
            demoMode={demoMode}
          />
        );
      case 'monitor':
        return (
          <RunMonitorPage
            activeExperimentId={activeExperimentId}
            demoMode={demoMode}
            onNavigate={setActivePage}
          />
        );
      case 'history':
        return <HistoryPage onSelectRun={(_runId) => setActivePage('traces')} demoMode={demoMode} />;
      case 'frameworks':
        return <FrameworkComparisonPage demoMode={demoMode} />;
      case 'models':
        return <ModelComparisonPage demoMode={demoMode} />;
      case 'retrieval':
        return <RetrievalAnalysisPage demoMode={demoMode} />;
      case 'latency':
        return <LatencyThroughputPage demoMode={demoMode} />;
      case 'hardware':
        return <HardwareMonitoringPage demoMode={demoMode} />;
      case 'energy':
        return <EnergyCostPage demoMode={demoMode} />;
      case 'agentic':
        return <AgenticAnalysisPage demoMode={demoMode} />;
      case 'statistics':
        return <StatisticalAnalysisPage demoMode={demoMode} />;
      case 'pareto':
        return <ParetoExplorerPage demoMode={demoMode} />;
      case 'traces':
        return <TraceExplorerPage demoMode={demoMode} />;
      case 'reports':
        return <ReportsExportPage demoMode={demoMode} />;
      case 'settings':
        return <SystemSettingsPage demoMode={demoMode} />;
      default:
        return <OverviewPage onNavigate={setActivePage} demoMode={demoMode} />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-sky-500/30 selection:text-sky-200">
      <Header demoMode={demoMode} setDemoMode={setDemoMode} />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar activePage={activePage} setActivePage={setActivePage} />
        <main className="flex-1 overflow-y-auto p-6 bg-slate-950/60">
          <div className="max-w-7xl mx-auto">{renderActivePage()}</div>
        </main>
      </div>
    </div>
  );
};

export default App;
