import React from 'react';

const IMPORTANCE_STYLES = {
  Critical: 'bg-rose-50 text-rose-700 border-rose-200',
  High: 'bg-orange-50 text-orange-700 border-orange-200',
  Medium: 'bg-amber-50 text-amber-700 border-amber-200',
  Low: 'bg-slate-100 text-slate-700 border-slate-200',
};

export function ImportanceBadge({ level }) {
  const cls = IMPORTANCE_STYLES[level] || IMPORTANCE_STYLES.Medium;
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${cls}`}>
      {level}
    </span>
  );
}

export function SkillTag({ label, variant = 'neutral' }) {
  const styles = {
    matched: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    partial: 'bg-amber-50 text-amber-700 border-amber-200',
    missing: 'bg-rose-50 text-rose-700 border-rose-200',
    neutral: 'bg-navy-50 text-navy-800 border-navy-100',
  };
  return (
    <span
      className={`inline-flex items-center rounded-lg border px-2.5 py-1 text-xs font-medium ${styles[variant] || styles.neutral}`}
    >
      {label}
    </span>
  );
}
