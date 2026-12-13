import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileBarChart2, ArrowRight, Plus, Search } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { analysisAPI, getApiErrorMessage } from '../services/api';
import { getScoreTheme } from '../components/ScoreGauge';

export default function ReportsPage() {
  const [reports, setReports] = useState([]);
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    (async () => {
      try {
        const { data } = await analysisAPI.history();
        setReports(data.reports || []);
      } catch (err) {
        setError(getApiErrorMessage(err, 'Failed to load analysis reports.'));
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const filtered = reports.filter((r) => {
    const q = query.toLowerCase();
    return (
      !q ||
      r.job_title?.toLowerCase().includes(q) ||
      r.company_name?.toLowerCase().includes(q) ||
      r.resume_filename?.toLowerCase().includes(q)
    );
  });

  return (
    <DashboardLayout
      title="My Reports"
      subtitle="Review all your saved resume compatibility analyses and track progress over time"
    >
      <div className="mb-6 flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div className="relative max-w-sm flex-1">
          <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            className="input-field pl-10"
            placeholder="Search by role, company, or resume..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
        <Link to="/analyze" className="btn-primary">
          <Plus className="h-4 w-4" /> New Analysis
        </Link>
      </div>

      {error && (
        <div className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="card-surface p-12 text-center text-sm text-slate-500">Loading your reports...</div>
      ) : filtered.length === 0 ? (
        <div className="card-surface p-12 text-center">
          <FileBarChart2 className="mx-auto h-10 w-10 text-slate-400" />
          <h3 className="mt-3 text-base font-bold text-navy-900">No analysis reports found</h3>
          <p className="mt-1 text-xs text-slate-500">
            {reports.length === 0
              ? 'Run your first resume analysis to see detailed match scores and skill gaps.'
              : 'No reports matched your search filter.'}
          </p>
          <Link to="/analyze" className="btn-primary mt-5">
            Analyze My Resume
          </Link>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {filtered.map((rep) => {
            const theme = getScoreTheme(rep.overall_score);
            return (
              <Link
                key={rep.id}
                to={`/reports/${rep.id}`}
                className="card-surface flex flex-col justify-between p-5 transition hover:-translate-y-0.5 hover:border-brand-purple/40 hover:shadow-card"
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h3 className="text-base font-bold text-navy-900">{rep.job_title}</h3>
                    <p className="text-xs text-slate-500">
                      {rep.company_name || 'Company not specified'} • {rep.resume_filename} (v{rep.resume_version})
                    </p>
                  </div>
                  <span className={`shrink-0 rounded-full border px-3 py-1 text-xs font-bold ${theme.badgeBg}`}>
                    {rep.overall_score}% • {rep.match_category}
                  </span>
                </div>

                <div className="mt-4 grid grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3 text-center text-xs">
                  <div>
                    <p className="text-slate-500">Skills</p>
                    <p className="font-bold text-navy-900">{rep.skill_score}%</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Semantic</p>
                    <p className="font-bold text-navy-900">{rep.semantic_score}%</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Projects/Exp</p>
                    <p className="font-bold text-navy-900">{rep.experience_score}%</p>
                  </div>
                </div>

                <div className="mt-4 flex items-center justify-between text-xs text-slate-500">
                  <span>{new Date(rep.created_at).toLocaleString()}</span>
                  <span className="inline-flex items-center gap-1 font-semibold text-brand-purple">
                    Open Report <ArrowRight className="h-3.5 w-3.5" />
                  </span>
                </div>
              </Link>
            );
          })}
        </div>
      )}
    </DashboardLayout>
  );
}
