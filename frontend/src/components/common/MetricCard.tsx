import React from 'react';
import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number;
  unit?: string;
  delta?: string;
  deltaType?: 'positive' | 'negative' | 'neutral';
  icon: LucideIcon;
  subtitle?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  unit,
  delta,
  deltaType = 'neutral',
  icon: Icon,
  subtitle,
}) => {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex flex-col justify-between">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-400">{title}</span>
        <div className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center text-slate-300">
          <Icon className="w-4 h-4 text-sky-400" />
        </div>
      </div>

      <div className="mt-3">
        <div className="flex items-baseline space-x-1.5">
          <span className="text-2xl font-bold tracking-tight text-white font-mono">{value}</span>
          {unit && <span className="text-xs text-slate-400 font-medium">{unit}</span>}
        </div>

        {(delta || subtitle) && (
          <div className="mt-1 flex items-center space-x-2 text-[11px]">
            {delta && (
              <span
                className={`font-medium ${
                  deltaType === 'positive'
                    ? 'text-emerald-400'
                    : deltaType === 'negative'
                    ? 'text-rose-400'
                    : 'text-slate-400'
                }`}
              >
                {delta}
              </span>
            )}
            {subtitle && <span className="text-slate-400">{subtitle}</span>}
          </div>
        )}
      </div>
    </div>
  );
};
