import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FileText,
  Briefcase,
  Gauge,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  Plus,
  GitCompareArrows,
  Map,
  TrendingUp,
} from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { authAPI, getApiErrorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { getScoreTheme } from '../components/ScoreGauge';

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        const res = await authAPI.getProfile();
        if (mounted) setData(res.data);
      } catch (err) {
        if (mounted) setError(getApiErrorMessage(err, 'Unable to load dashboard summary.'));
      } finally {
        if (mounted) setLoading(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, []);

  const stats = data?.stats || {};
  const recentAnalyses = data?.recent_analyses || [];
  const recentComparisons = data?.recent_comparisons || [];
  const roadmaps = data?.learning_roadmaps || [];

  const cards = [
    {
      label: 'Total Resumes Analyzed',
      value: stats.total_resumes ?? 0,
      icon: FileText,
      tone: 'bg-navy-50 text-navy-800',
    },
    {
      label: 'Jobs Compared',
      value: stats.jobs_compared ?? 0,
      icon: Briefcase,
      tone: 'bg-indigo-50 text-indigo-700',
    },
    {
      label: 'Latest Match Score',
      value: stats.latest_match_score !== null && stats.latest_match_score !== undefined ? `${stats.latest_match_score}%` : '—',
      icon: Gauge,
      tone: 'bg-brand-lightPurple text-brand-purple',
    },
    {
      label: 'Skills Identified',
      value: stats.skills_identified ?? 0,
      icon: CheckCircle2,
      tone: 'bg-emerald-50 text-emerald-700',
    },
    {
      label: 'Skills to Improve',
      value: stats.skills_to_improve ?? 0,
      icon: AlertTriangle,
      tone: 'bg-amber-50 text-amber-700',
    },
  ];

  return (
    <DashboardLayout
      title={`Welcome back, ${user?.full_name || 'Candidate'}!`}
      subtitle="Ready to take the next step toward your dream career?"
    >
      {error && (
        <div className="mb-6 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {cards.map(({ label, value, icon: Icon, tone }) => (
          <div key={label} className="card-surface p-5">
            <div className="flex items-center justify-between">
              <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${tone}`}>
                <Icon className="h-5 w-5" />
              </div>
            </div>
            <p className="mt-4 text-2xl font-extrabold text-navy-950">
              {loading ? '...' : value}
            </p>
            <p className="mt-0.5 text-xs font-medium text-slate-500">{label}</p>
          </div>
        ))}
      </div>

      {/* Start New Analysis Banner */}
      <div className="mt-6 rounded-2xl bg-gradient-to-r from-navy-900 via-navy-800 to-brand-purple p-6 text-white shadow-card sm:flex sm:items-center sm:justify-between">
        <div>
          <h2 className="text-lg font-bold">Start New Analysis</h2>
          <p className="mt-1 text-sm text-navy-100">
            Upload your latest PDF or DOCX resume and compare it against a real job description.
          </p>
        </div>
        <div className="mt-4 flex flex-wrap gap-3 sm:mt-0">
          <Link
            to="/analyze"
            className="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-bold text-navy-950 shadow-sm transition hover:bg-slate-100"
          >
            <Plus className="h-4 w-4 text-brand-purple" />
            <span>New Resume Analysis</span>
          </Link>
          <Link
            to="/compare"
            className="inline-flex items-center gap-2 rounded-xl border border-white/25 bg-white/10 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-white/20"
          >
            <GitCompareArrows className="h-4 w-4" />
            <span>Compare Versions</span>
          </Link>
        </div>
      </div>

      {/* Main Grid */}
      <div className="mt-8 grid gap-6 lg:grid-cols-12">
        {/* Recent Analysis History */}
        <div className="card-surface p-6 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="text-base font-bold text-navy-900">Recent Analysis History</h3>
            <Link to="/reports" className="text-xs font-semibold text-brand-purple hover:underline">
              View all reports
            </Link>
          </div>

          {loading ? (
            <p className="py-8 text-center text-sm text-slate-500">Loading recent analyses...</p>
          ) : recentAnalyses.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-200 bg-slate-50/70 p-8 text-center">
              <FileText className="mx-auto h-9 w-9 text-slate-400" />
              <p className="mt-3 text-sm font-semibold text-navy-900">No analyses yet</p>
              <p className="mt-1 text-xs text-slate-500">
                Upload a resume and paste a target job description to generate your first compatibility report.
              </p>
              <Link to="/analyze" className="btn-primary mt-4">
                Start Free Analysis
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {recentAnalyses.map((item) => {
                const theme = getScoreTheme(item.overall_score);
                return (
                  <Link
                    key={item.id}
                    to={`/reports/${item.id}`}
                    className="flex items-center justify-between gap-4 rounded-xl border border-slate-200/80 p-4 transition hover:border-brand-purple/40 hover:bg-slate-50/70"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-bold text-navy-900">
                        {item.job_title}
                        {item.company_name ? ` • ${item.company_name}` : ''}
                      </p>
                      <p className="mt-0.5 truncate text-xs text-slate-500">
                        {item.resume_filename} (v{item.resume_version}) •{' '}
                        {item.created_at ? new Date(item.created_at).toLocaleDateString() : ''}
                      </p>
                    </div>
                    <div className="flex shrink-0 items-center gap-3">
                      <span className={`rounded-full border px-2.5 py-0.5 text-xs font-bold ${theme.badgeBg}`}>
                        {item.overall_score}%
                      </span>
                      <ArrowRight className="h-4 w-4 text-slate-400" />
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </div>

        {/* Right Column: Comparisons + Roadmaps */}
        <div className="space-y-6 lg:col-span-5">
          <div className="card-surface p-6">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-bold text-navy-900">Previous Resume Comparisons</h3>
              <Link to="/compare" className="text-xs font-semibold text-brand-purple hover:underline">
                Compare
              </Link>
            </div>
            {recentComparisons.length === 0 ? (
              <p className="text-xs leading-relaxed text-slate-500">
                After improving your resume using AI suggestions, upload the updated file in Compare Resumes to track
                your score gain.
              </p>
            ) : (
              <div className="space-y-3">
                {recentComparisons.map((comp) => (
                  <Link
                    key={comp.id}
                    to={`/compare?id=${comp.id}`}
                    className="flex items-center justify-between rounded-xl border border-slate-200/80 p-3.5 hover:bg-slate-50"
                  >
                    <div>
                      <p className="text-xs font-bold text-navy-900">
                        {comp.updated_summary?.job_title || 'Target Role'}
                      </p>
                      <p className="text-[11px] text-slate-500">
                        {comp.original_summary?.overall_score}% → {comp.updated_summary?.overall_score}%
                      </p>
                    </div>
                    <span
                      className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-bold ${
                        comp.score_difference >= 0
                          ? 'bg-emerald-50 text-emerald-700'
                          : 'bg-rose-50 text-rose-700'
                      }`}
                    >
                      <TrendingUp className="h-3.5 w-3.5" />
                      {comp.score_difference >= 0 ? `+${comp.score_difference}%` : `${comp.score_difference}%`}
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </div>

          <div className="card-surface p-6">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-bold text-navy-900">Recommended Learning Paths</h3>
              <Link to="/roadmap" className="text-xs font-semibold text-brand-purple hover:underline">
                All roadmaps
              </Link>
            </div>
            {roadmaps.length === 0 ? (
              <div className="flex items-start gap-3 text-xs text-slate-500">
                <Map className="mt-0.5 h-5 w-5 shrink-0 text-brand-purple" />
                <span>
                  Open any analysis report and click &ldquo;Generate Learning Roadmap&rdquo; to create a personalized
                  week-by-week plan with progress tracking.
                </span>
              </div>
            ) : (
              <div className="space-y-3">
                {roadmaps.map((rm) => (
                  <Link
                    key={rm.id}
                    to={`/roadmap?roadmapId=${rm.id}`}
                    className="block rounded-xl border border-slate-200/80 p-3.5 hover:bg-slate-50"
                  >
                    <div className="flex items-center justify-between">
                      <p className="text-xs font-bold text-navy-900">{rm.job_title}</p>
                      <span className="text-xs font-semibold text-brand-purple">{rm.progress}%</span>
                    </div>
                    <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-navy-700 to-brand-purple"
                        style={{ width: `${rm.progress}%` }}
                      />
                    </div>
                    <p className="mt-1.5 text-[11px] text-slate-500">
                      {rm.completed_topics} of {rm.total_topics} topics completed
                    </p>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
