import React from 'react';
import { AlertCircle, CheckCircle2 } from 'lucide-react';

interface DemoBadgeProps {
  demoMode: boolean;
}

export const DemoBadge: React.FC<DemoBadgeProps> = ({ demoMode }) => {
  if (demoMode) {
    return (
      <div className="bg-amber-950/40 border border-amber-800/60 px-3 py-1.5 rounded-lg flex items-center space-x-2 text-xs text-amber-300 mb-4">
        <AlertCircle className="w-4 h-4 shrink-0 text-amber-400" />
        <span>
          <strong>DEMO PREVIEW MODE:</strong> Displaying calibrated reference datasets. To trigger actual physical GPU executions, toggle to "Real Hardware Run".
        </span>
      </div>
    );
  }

  return (
    <div className="bg-emerald-950/40 border border-emerald-800/60 px-3 py-1.5 rounded-lg flex items-center space-x-2 text-xs text-emerald-300 mb-4">
      <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-400" />
      <span>
        <strong>LIVE HARDWARE MODE:</strong> Connected directly to active Ollama endpoint and local NVIDIA GPU / NVML power sensors.
      </span>
    </div>
  );
};
