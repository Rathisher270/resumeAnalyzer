import React from 'react';

export function getScoreTheme(score) {
  if (score >= 85) {
    return {
      stroke: '#059669',
      badgeBg: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      text: 'text-emerald-700',
      label: 'Excellent Match',
    };
  }
  if (score >= 70) {
    return {
      stroke: '#6d28d9',
      badgeBg: 'bg-violet-50 text-brand-purple border-violet-200',
      text: 'text-brand-purple',
      label: 'Good Match',
    };
  }
  if (score >= 50) {
    return {
      stroke: '#d97706',
      badgeBg: 'bg-amber-50 text-amber-700 border-amber-200',
      text: 'text-amber-700',
      label: 'Moderate Match',
    };
  }
  return {
    stroke: '#dc2626',
    badgeBg: 'bg-rose-50 text-rose-700 border-rose-200',
    text: 'text-rose-700',
    label: 'Needs Improvement',
  };
}

export default function ScoreGauge({ score = 0, category, size = 168 }) {
  const normalized = Math.max(0, Math.min(100, Number(score) || 0));
  const strokeWidth = 12;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (normalized / 100) * circumference;
  const theme = getScoreTheme(normalized);

  return (
    <div className="flex flex-col items-center">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        <svg className="-rotate-90 transform" width={size} height={size}>
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke="#e2e8f0"
            strokeWidth={strokeWidth}
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke={theme.stroke}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={dashOffset}
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-extrabold tracking-tight text-navy-900">
            {normalized.toFixed(0)}%
          </span>
          <span className="text-xs font-medium text-slate-500">Match Score</span>
        </div>
      </div>
      <span
        className={`mt-3 inline-flex items-center rounded-full border px-3.5 py-1 text-xs font-semibold ${theme.badgeBg}`}
      >
        {category || theme.label}
      </span>
    </div>
  );
}
