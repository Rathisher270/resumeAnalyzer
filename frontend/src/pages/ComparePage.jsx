import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  GitCompareArrows,
  TrendingUp,
  TrendingDown,
  CheckCircle2,
  XCircle,
  Sparkles,
  ArrowRight,
  AlertCircle,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import DashboardLayout from '../layouts/DashboardLayout';
import FileDropzone from '../components/FileDropzone';
import { analysisAPI, getApiErrorMessage, resumeAPI } from '../services/api';

export default function ComparePage() {
  const [searchParams] = useSearchParams();
  const initialAnalysisId = searchParams.get('originalAnalysisId') || '';
  const initialCompId = searchParams.get('id') || '';

  const [reports, setReports] = useState([]);
  const [comparisons, setComparisons] = useState([]);
  const [selectedOrigId, setSelectedOrigId] = useState(initialAnalysisId);

  const [updatedResume, setUpdatedResume] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadError, setUploadError] = useState('');

  const [comparing, setComparing] = useState(false);
  const [error, setError] = useState('');
  const [activeComparison, setActiveComparison] = useState(null);

  useEffect(() => {
    (async () => {
      try {
        const [repRes, compRes] = await Promise.all([
          analysisAPI.history(),
          analysisAPI.comparisons(),
        ]);
        const repList = repRes.data.reports || [];
        const compList = compRes.data.comparisons || [];
        setReports(repList);
        setComparisons(compList);

        if (!initialAnalysisId && repList.length > 0) {
          setSelectedOrigId(String(repList[0].id));
        }
        if (initialCompId) {
          const found = compList.find((c) => String(c.id) === String(initialCompId));
          if (found) setActiveComparison(found);
        } else if (compList.length > 0 && !initialAnalysisId) {
          setActiveComparison(compList[0]);
        }
      } catch (err) {
        setError(getApiErrorMessage(err, 'Unable to load reports for comparison.'));
      }
    })();
  }, [initialAnalysisId, initialCompId]);

  const origReportObj = reports.find((r) => String(r.id) === String(selectedOrigId));

  const handleUploadUpdated = async (file) => {
    setUploadError('');
    setUploading(true);
    setUploadProgress(0);
    try {
      const { data } = await resumeAPI.upload(
        file,
        (evt) => {
          if (evt.total) setUploadProgress(Math.round((evt.loaded / evt.total) * 100));
        },
        origReportObj?.resume_id || null
      );
      setUpdatedResume(data.resume);
    } catch (err) {
      setUploadError(getApiErrorMessage(err, 'Failed to upload updated resume.'));
    } finally {
      setUploading(false);
    }
  };

  const handleRunCompare = async (e) => {
    e.preventDefault();
    setError('');
    if (!selectedOrigId) {
      setError('Please select an original analysis report to compare against.');
      return;
    }
    if (!updatedResume) {
      setError('Please upload your updated resume file first.');
      return;
    }

    setComparing(true);
    try {
      const { data } = await analysisAPI.compare({
        original_analysis_id: Number(selectedOrigId),
        updated_resume_id: updatedResume.id,
      });
      setActiveComparison(data.comparison);
      setComparisons((prev) => [data.comparison, ...prev]);
    } catch (err) {
      setError(getApiErrorMessage(err, 'Unable to compare resume versions.'));
    } finally {
      setComparing(false);
    }
  };

  const compDetails = activeComparison?.comparison || {};
  const origSummary = activeComparison?.original_summary;
  const updSummary = activeComparison?.updated_summary;

  const chartData =
    origSummary && updSummary
      ? [
          {
            metric: 'Overall Score',
            Original: origSummary.overall_score,
            Updated: updSummary.overall_score,
          },
          {
            metric: 'Skill Coverage',
            Original: origSummary.skill_score,
            Updated: updSummary.skill_score,
          },
          {
            metric: 'Semantic Match',
            Original: origSummary.semantic_score,
            Updated: updSummary.semantic_score,
          },
          {
            metric: 'Projects & Exp',
            Original: origSummary.experience_score,
            Updated: updSummary.experience_score,
          },
        ]
      : [];

  return (
    <DashboardLayout
      title="Track Your Resume Improvement"
      subtitle="Upload an improved resume and compare it against the exact same job description"
    >
      {/* Setup Form */}
      <form onSubmit={handleRunCompare} className="card-surface mb-6 p-6">
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="space-y-3 lg:col-span-5">
            <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
              1. Select Original Analysis Baseline
            </label>
            {reports.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-200 p-4 text-xs text-slate-500">
                No previous analyses found.{' '}
                <Link to="/analyze" className="font-semibold text-brand-purple underline">
                  Run your first analysis
                </Link>{' '}
                before comparing versions.
              </div>
            ) : (
              <select
                className="input-field"
                value={selectedOrigId}
                onChange={(e) => setSelectedOrigId(e.target.value)}
              >
                {reports.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.job_title} • {r.resume_filename} (v{r.resume_version}) — {r.overall_score}%
                  </option>
                ))}
              </select>
            )}
            <p className="text-xs text-slate-500">
              Your original analysis is preserved untouched. The updated resume will be scored against the exact same
              target job description.
            </p>
          </div>

          <div className="space-y-3 lg:col-span-7">
            <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
              2. Upload Improved Resume (PDF / DOCX)
            </label>
            <FileDropzone
              onFileSelected={handleUploadUpdated}
              uploadedResume={updatedResume}
              onClear={() => setUpdatedResume(null)}
              uploading={uploading}
              uploadProgress={uploadProgress}
              error={uploadError}
            />
          </div>
        </div>

        {error && (
          <div className="mt-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="mt-5 flex justify-end">
          <button
            type="submit"
            disabled={comparing || uploading || reports.length === 0}
            className="btn-primary"
          >
            <GitCompareArrows className="h-4 w-4" />
            <span>{comparing ? 'Comparing Versions...' : 'Compare Against Original'}</span>
          </button>
        </div>
      </form>

      {/* Active Comparison Results */}
      {activeComparison && (
        <div className="space-y-6">
          {/* Score Comparison Summary */}
          <div className="grid gap-4 md:grid-cols-3">
            <div className="card-surface p-5 text-center">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Original Match Score</p>
              <p className="mt-2 text-4xl font-extrabold text-slate-700">
                {compDetails.original_overall_score}%
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {origSummary?.resume_filename} (v{origSummary?.resume_version})
              </p>
            </div>

            <div className="card-surface p-5 text-center">
              <p className="text-xs font-semibold uppercase tracking-wide text-brand-purple">Updated Match Score</p>
              <p className="mt-2 text-4xl font-extrabold text-navy-950">
                {compDetails.updated_overall_score}%
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {updSummary?.resume_filename} (v{updSummary?.resume_version})
              </p>
            </div>

            <div className="card-surface flex flex-col items-center justify-center p-5 text-center">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Score Difference</p>
              <div
                className={`mt-2 inline-flex items-center gap-1.5 text-3xl font-extrabold ${
                  activeComparison.score_difference >= 0 ? 'text-emerald-600' : 'text-rose-600'
                }`}
              >
                {activeComparison.score_difference >= 0 ? (
                  <TrendingUp className="h-7 w-7" />
                ) : (
                  <TrendingDown className="h-7 w-7" />
                )}
                <span>
                  {activeComparison.score_difference >= 0
                    ? `+${activeComparison.score_difference}`
                    : activeComparison.score_difference}{' '}
                  pts
                </span>
              </div>
              <Link
                to={`/reports/${activeComparison.updated_analysis_id}`}
                className="mt-2 inline-flex items-center gap-1 text-xs font-semibold text-brand-purple hover:underline"
              >
                Open Full Updated Report <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </div>
          </div>

          {/* Side-by-Side Comparison Chart */}
          <div className="card-surface p-6">
            <h3 className="text-base font-bold text-navy-900">Before vs. After Component Breakdown</h3>
            <div className="mt-4 h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="metric" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(v) => `${v}%`} />
                  <Legend />
                  <Bar dataKey="Original" fill="#94a3b8" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="Updated" fill="#6d28d9" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {compDetails.ai_explanation && (
              <div className="mt-4 rounded-xl border border-violet-200 bg-brand-lightPurple/40 p-4 text-xs leading-relaxed text-navy-900">
                <p className="mb-1 flex items-center gap-1.5 font-bold text-brand-purple">
                  <Sparkles className="h-4 w-4" /> What Changed
                </p>
                <p>{compDetails.ai_explanation}</p>
              </div>
            )}
          </div>

          {/* Side-by-Side Skills & Sections */}
          <div className="grid gap-6 md:grid-cols-2">
            <div className="card-surface p-6">
              <h3 className="mb-3 flex items-center gap-2 text-base font-bold text-navy-900">
                <CheckCircle2 className="h-5 w-5 text-emerald-600" /> Newly Matched Skills &amp; Improvements
              </h3>
              <div className="flex flex-wrap gap-2">
                {(compDetails.newly_matched_skills || []).length > 0 ? (
                  compDetails.newly_matched_skills.map((s) => (
                    <span
                      key={s}
                      className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700"
                    >
                      + {s}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">No newly matched technical skills detected yet.</p>
                )}
              </div>

              {(compDetails.improved_sections || []).length > 0 && (
                <div className="mt-5">
                  <p className="mb-2 text-xs font-bold uppercase text-slate-600">Improved Resume Sections</p>
                  <ul className="space-y-1 text-xs text-slate-700">
                    {compDetails.improved_sections.map((sec, i) => (
                      <li key={i}>• {sec}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <div className="card-surface p-6">
              <h3 className="mb-3 flex items-center gap-2 text-base font-bold text-navy-900">
                <XCircle className="h-5 w-5 text-rose-600" /> Remaining Missing Skills &amp; Next Actions
              </h3>
              <div className="flex flex-wrap gap-2">
                {(compDetails.remaining_missing_skills || []).length > 0 ? (
                  compDetails.remaining_missing_skills.map((s) => (
                    <span
                      key={s}
                      className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-1 text-xs font-semibold text-rose-700"
                    >
                      {s}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-emerald-700">All required skills are now covered!</p>
                )}
              </div>

              {(compDetails.remaining_recommendations || []).length > 0 && (
                <div className="mt-5">
                  <p className="mb-2 text-xs font-bold uppercase text-slate-600">Remaining Recommendations</p>
                  <ul className="space-y-1 text-xs text-slate-700">
                    {compDetails.remaining_recommendations.map((rec, i) => (
                      <li key={i}>• {rec}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* History Switcher */}
      {comparisons.length > 1 && (
        <div className="card-surface mt-6 p-6">
          <h3 className="mb-3 text-sm font-bold text-navy-900">Comparison History</h3>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {comparisons.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setActiveComparison(c)}
                className={`rounded-xl border p-3 text-left text-xs transition ${
                  activeComparison?.id === c.id
                    ? 'border-brand-purple bg-brand-lightPurple/40'
                    : 'border-slate-200 hover:bg-slate-50'
                }`}
              >
                <p className="font-bold text-navy-900">{c.updated_summary?.job_title || 'Target Role'}</p>
                <p className="mt-0.5 text-slate-500">
                  {c.original_summary?.overall_score}% → {c.updated_summary?.overall_score}% (
                  {c.score_difference >= 0 ? `+${c.score_difference}` : c.score_difference} pts)
                </p>
              </button>
            ))}
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
