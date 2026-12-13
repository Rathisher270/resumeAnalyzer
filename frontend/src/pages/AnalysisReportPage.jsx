import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  Download,
  Sparkles,
  Map,
  GitCompareArrows,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Award,
  Copy,
  Check,
  Info,
  RefreshCw,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import DashboardLayout from '../layouts/DashboardLayout';
import ScoreGauge from '../components/ScoreGauge';
import { ImportanceBadge } from '../components/SkillBadge';
import {
  analysisAPI,
  getApiErrorMessage,
  learningAPI,
  recommendationsAPI,
  reportAPI,
} from '../services/api';

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false);
  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard fallback ignored
    }
  };
  return (
    <button
      type="button"
      onClick={handleCopy}
      className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50"
    >
      {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
      <span>{copied ? 'Copied' : 'Copy'}</span>
    </button>
  );
}

export default function AnalysisReportPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [recs, setRecs] = useState(null);
  const [recsLoading, setRecsLoading] = useState(false);
  const [recsError, setRecsError] = useState('');

  const [roadmapLoading, setRoadmapLoading] = useState(false);
  const [roadmapError, setRoadmapError] = useState('');

  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    let mounted = true;
    (async () => {
      setLoading(true);
      try {
        const { data } = await analysisAPI.getById(id);
        if (mounted) {
          setReport(data.report);
          setRecs(data.report.recommendations || null);
        }
      } catch (err) {
        if (mounted) setError(getApiErrorMessage(err, 'Unable to load analysis report.'));
      } finally {
        if (mounted) setLoading(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, [id]);

  const handleGenerateRecs = async (force = false) => {
    setRecsError('');
    setRecsLoading(true);
    try {
      const { data } = await recommendationsAPI.generate(Number(id), force);
      setRecs(data.recommendations);
      setActiveTab('improvements');
    } catch (err) {
      setRecsError(getApiErrorMessage(err, 'Unable to generate AI resume suggestions.'));
    } finally {
      setRecsLoading(false);
    }
  };

  const handleGenerateRoadmap = async () => {
    setRoadmapError('');
    setRoadmapLoading(true);
    try {
      const { data } = await learningAPI.generate(Number(id));
      navigate(`/roadmap?roadmapId=${data.roadmap.id}`);
    } catch (err) {
      setRoadmapError(getApiErrorMessage(err, 'Unable to generate learning roadmap.'));
    } finally {
      setRoadmapLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    setDownloadingPdf(true);
    try {
      const response = await reportAPI.downloadPdf(Number(id));
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `ResumeIQ_Report_${id}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to download PDF report.'));
    } finally {
      setDownloadingPdf(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Your Resume Analysis Report">
        <div className="card-surface p-12 text-center text-sm text-slate-500">
          Loading analysis details...
        </div>
      </DashboardLayout>
    );
  }

  if (error || !report) {
    return (
      <DashboardLayout title="Your Resume Analysis Report">
        <div className="card-surface p-8 text-center">
          <p className="text-sm font-medium text-rose-600">{error || 'Report not found.'}</p>
          <Link to="/reports" className="btn-secondary mt-4">
            Back to My Reports
          </Link>
        </div>
      </DashboardLayout>
    );
  }

  const analysis = report.analysis || {};
  const matchedSkills = analysis.matched_skills || [];
  const missingSkills = analysis.missing_skills || [];
  const partialSkills = analysis.partial_skills || [];
  const strengths = analysis.strengths || [];
  const methodology = analysis.methodology || {};
  const aiSummary = analysis.ai_summary;

  const breakdownData = [
    { name: 'Skill Coverage (50%)', score: report.skill_score, color: '#1f3b6e' },
    { name: 'Semantic Match (30%)', score: report.semantic_score, color: '#6d28d9' },
    { name: 'Projects & Exp (20%)', score: report.experience_score, color: '#4f46e5' },
  ];

  return (
    <DashboardLayout
      title="Your Resume Analysis Report"
      subtitle={`${report.job_title}${report.company_name ? ` at ${report.company_name}` : ''} • ${
        report.resume_filename
      } (v${report.resume_version})`}
    >
      {/* Action Bar */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {[
            { key: 'overview', label: 'Match Overview & Skills' },
            { key: 'improvements', label: 'Improve Your Resume with AI' },
          ].map((tab) => (
            <button
              key={tab.key}
              type="button"
              onClick={() => setActiveTab(tab.key)}
              className={`rounded-xl px-4 py-2 text-sm font-semibold transition ${
                activeTab === tab.key
                  ? 'bg-navy-900 text-white shadow-sm'
                  : 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            onClick={handleDownloadPdf}
            disabled={downloadingPdf}
            className="btn-secondary py-2"
          >
            <Download className="h-4 w-4" />
            <span>{downloadingPdf ? 'Generating PDF...' : 'Download PDF'}</span>
          </button>

          {report.roadmap_id ? (
            <Link to={`/roadmap?roadmapId=${report.roadmap_id}`} className="btn-secondary py-2">
              <Map className="h-4 w-4 text-brand-purple" />
              <span>View Learning Roadmap</span>
            </Link>
          ) : (
            <button
              type="button"
              onClick={handleGenerateRoadmap}
              disabled={roadmapLoading}
              className="btn-secondary py-2"
            >
              <Map className="h-4 w-4 text-brand-purple" />
              <span>{roadmapLoading ? 'Building Roadmap...' : 'Generate Learning Roadmap'}</span>
            </button>
          )}

          <Link to={`/compare?originalAnalysisId=${report.id}`} className="btn-primary py-2">
            <GitCompareArrows className="h-4 w-4" />
            <span>Compare Updated Resume</span>
          </Link>
        </div>
      </div>

      {roadmapError && (
        <div className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-700">
          {roadmapError}
        </div>
      )}

      {activeTab === 'overview' ? (
        <div className="space-y-6">
          {/* Top Score + Breakdown Card */}
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="card-surface flex flex-col items-center justify-center p-6 text-center lg:col-span-4">
              <ScoreGauge score={report.overall_score} category={report.match_category} />
              <p className="mt-4 text-xs leading-relaxed text-slate-600">
                {aiSummary?.short_explanation ||
                  'Compatibility score calculated transparently from weighted skill coverage, semantic similarity, and project/experience relevance.'}
              </p>
              <p className="mt-2 text-[11px] text-slate-400">
                Guidance metric only — not an automated hiring probability.
              </p>
            </div>

            <div className="card-surface p-6 lg:col-span-8">
              <h2 className="text-base font-bold text-navy-900">Score Breakdown</h2>
              <p className="mt-0.5 text-xs text-slate-500">{methodology.formula}</p>

              <div className="mt-4 h-48 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={breakdownData} layout="vertical" margin={{ left: 10, right: 24 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <YAxis type="category" dataKey="name" width={150} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(val) => `${val}%`} />
                    <Bar dataKey="score" radius={[0, 8, 8, 0]} barSize={22}>
                      {breakdownData.map((entry) => (
                        <Cell key={entry.name} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="mt-3 flex flex-wrap items-center gap-3 rounded-xl bg-slate-50 px-3.5 py-2.5 text-[11px] text-slate-600">
                <Info className="h-4 w-4 shrink-0 text-brand-purple" />
                <span>
                  Semantic Engine: <strong>{methodology.semantic_model || methodology.semantic_method}</strong> •{' '}
                  {methodology.entry_level_adjusted
                    ? 'Entry-level / fresher friendly scoring applied.'
                    : 'Standard experience weighting applied.'}
                </span>
              </div>
            </div>
          </div>

          {/* AI Analysis Summary */}
          <div className="card-surface p-6">
            <div className="mb-3 flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-brand-purple" />
              <h2 className="text-base font-bold text-navy-900">AI Analysis Summary</h2>
            </div>

            {aiSummary ? (
              <div className="space-y-4">
                <p className="text-sm leading-relaxed text-slate-700">{aiSummary.overall_suitability}</p>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="rounded-xl bg-emerald-50/60 p-4">
                    <h4 className="text-xs font-bold uppercase tracking-wide text-emerald-800">
                      Strongest Matching Areas
                    </h4>
                    <ul className="mt-2 space-y-1.5 text-xs text-slate-700">
                      {(aiSummary.strongest_matching_areas || []).map((b, i) => (
                        <li key={i}>• {b}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-rose-50/60 p-4">
                    <h4 className="text-xs font-bold uppercase tracking-wide text-rose-800">Major Skill Gaps</h4>
                    <ul className="mt-2 space-y-1.5 text-xs text-slate-700">
                      {(aiSummary.major_skill_gaps || []).map((b, i) => (
                        <li key={i}>• {b}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-brand-lightPurple/70 p-4">
                    <h4 className="text-xs font-bold uppercase tracking-wide text-brand-purple">
                      Top Improvement Priorities
                    </h4>
                    <ul className="mt-2 space-y-1.5 text-xs text-slate-700">
                      {(aiSummary.improvement_priorities || []).map((b, i) => (
                        <li key={i}>• {b}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            ) : (
              <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-800">
                <p className="font-semibold">Gemini Contextual Summary Unavailable</p>
                <p className="mt-1">
                  {analysis.ai_error ||
                    'Configure GEMINI_API_KEY in your backend .env file to enable AI-written narrative explanations. All quantitative scores and NLP skill matches below are genuinely computed.'}
                </p>
              </div>
            )}
          </div>

          {/* Matched Skills */}
          <div className="card-surface p-6">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                <h2 className="text-base font-bold text-navy-900">
                  Skills That Match Your Target Job ({matchedSkills.length})
                </h2>
              </div>
            </div>
            {matchedSkills.length === 0 ? (
              <p className="text-xs text-slate-500">
                No direct skill matches were detected between your resume and this job description.
              </p>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {matchedSkills.map((sk) => (
                  <div key={sk.name} className="rounded-xl border border-emerald-200/80 bg-emerald-50/40 p-4">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-bold text-navy-900">{sk.name}</span>
                      <span className="rounded-md bg-white px-2 py-0.5 text-[10px] font-semibold text-emerald-700">
                        {sk.category}
                      </span>
                    </div>
                    <p className="mt-1.5 text-xs text-slate-600">
                      <strong>Found in:</strong> {sk.found_in}
                    </p>
                    <p className="mt-1 text-xs text-slate-600">{sk.why_matches}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Partially Matched Skills */}
          {partialSkills.length > 0 && (
            <div className="card-surface p-6">
              <div className="mb-4 flex items-center gap-2">
                <AlertTriangle className="h-5 w-5 text-amber-600" />
                <h2 className="text-base font-bold text-navy-900">
                  Partially Matched Skills ({partialSkills.length})
                </h2>
              </div>
              <div className="grid gap-3 md:grid-cols-2">
                {partialSkills.map((p) => (
                  <div key={p.name} className="rounded-xl border border-amber-200 bg-amber-50/50 p-4">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-bold text-navy-900">{p.name}</span>
                      <span className="rounded-md bg-white px-2 py-0.5 text-[11px] font-semibold text-amber-700">
                        Related: {p.related_resume_skill}
                      </span>
                    </div>
                    <p className="mt-2 text-xs leading-relaxed text-slate-700">{p.explanation}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Missing Skills */}
          <div className="card-surface p-6">
            <div className="mb-4 flex items-center gap-2">
              <XCircle className="h-5 w-5 text-rose-600" />
              <h2 className="text-base font-bold text-navy-900">
                Skills You Need to Improve ({missingSkills.length})
              </h2>
            </div>
            {missingSkills.length === 0 ? (
              <p className="text-xs text-emerald-700">
                Great job! No missing required technical skills were detected for this role.
              </p>
            ) : (
              <div className="space-y-3">
                {missingSkills.map((sk) => (
                  <div key={sk.name} className="rounded-xl border border-slate-200 p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2.5">
                        <span className="text-sm font-bold text-navy-900">{sk.name}</span>
                        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600">
                          {sk.category}
                        </span>
                        <span className="rounded-md bg-navy-50 px-2 py-0.5 text-[11px] font-medium text-navy-700">
                          {sk.gap_type}
                        </span>
                      </div>
                      <ImportanceBadge level={sk.importance} />
                    </div>
                    <p className="mt-2 text-xs text-slate-600">
                      <strong>Job Requirement:</strong> {sk.job_requirement_explanation}
                    </p>
                    <p className="mt-1 text-xs text-slate-600">
                      <strong>Why Not Found:</strong> {sk.why_not_found}
                    </p>
                    <p className="mt-1 text-xs text-navy-800">
                      <strong>How to Acquire:</strong> {sk.suggested_acquisition}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Resume Strengths */}
          <div className="card-surface p-6">
            <div className="mb-4 flex items-center gap-2">
              <Award className="h-5 w-5 text-brand-purple" />
              <h2 className="text-base font-bold text-navy-900">Resume Strengths</h2>
            </div>
            {strengths.length === 0 ? (
              <p className="text-xs text-slate-500">
                Add detailed projects, certifications, and skills to highlight your core strengths.
              </p>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2">
                {strengths.map((st, idx) => (
                  <div key={idx} className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
                    <p className="text-xs font-bold uppercase tracking-wide text-brand-purple">{st.area}</p>
                    <p className="mt-1 text-xs leading-relaxed text-slate-700">{st.detail}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Personalized Resume Improvement Assistant Tab */
        <div className="space-y-6">
          <div className="card-surface flex flex-col justify-between gap-4 p-6 sm:flex-row sm:items-center">
            <div>
              <h2 className="text-lg font-bold text-navy-900">Improve Your Resume with AI</h2>
              <p className="mt-1 text-xs text-slate-500">
                Tailored suggestions grounded strictly in your actual resume and target job description — never
                fabricated experience.
              </p>
            </div>
            <button
              type="button"
              onClick={() => handleGenerateRecs(Boolean(recs))}
              disabled={recsLoading}
              className="btn-primary shrink-0"
            >
              <RefreshCw className={`h-4 w-4 ${recsLoading ? 'animate-spin' : ''}`} />
              <span>{recsLoading ? 'Generating...' : recs ? 'Regenerate Suggestions' : 'Generate AI Suggestions'}</span>
            </button>
          </div>

          {recsError && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-700">
              {recsError}
            </div>
          )}

          {!recs && !recsLoading && (
            <div className="card-surface p-10 text-center">
              <Sparkles className="mx-auto h-10 w-10 text-brand-purple" />
              <h3 className="mt-3 text-base font-bold text-navy-900">
                Ready to tailor your resume for {report.job_title}?
              </h3>
              <p className="mx-auto mt-1 max-w-lg text-xs text-slate-500">
                Click &ldquo;Generate AI Suggestions&rdquo; to get copy-ready professional summary improvements, project
                bullet rewrites, and ATS optimization checks.
              </p>
              <button type="button" onClick={() => handleGenerateRecs(false)} className="btn-primary mt-5">
                Generate AI Suggestions
              </button>
            </div>
          )}

          {recs && (
            <div className="space-y-6">
              {/* Professional Summary */}
              {recs.professional_summary && (
                <div className="card-surface p-6">
                  <div className="mb-3 flex items-center justify-between">
                    <h3 className="text-base font-bold text-navy-900">Professional Summary Improvement</h3>
                    {recs.professional_summary.improved_summary && (
                      <CopyButton text={recs.professional_summary.improved_summary} />
                    )}
                  </div>
                  <p className="text-xs text-slate-500">{recs.professional_summary.current_assessment}</p>
                  <div className="mt-3 rounded-xl border border-violet-200 bg-brand-lightPurple/50 p-4 text-sm leading-relaxed text-navy-950">
                    {recs.professional_summary.improved_summary}
                  </div>
                </div>
              )}

              {/* Technical Skills Improvement */}
              {recs.technical_skills && (
                <div className="card-surface p-6">
                  <h3 className="text-base font-bold text-navy-900">Technical Skills Organization</h3>
                  <p className="mt-1 text-xs text-slate-600">{recs.technical_skills.organization_tip}</p>
                  <div className="mt-4 grid gap-4 md:grid-cols-2">
                    <div className="rounded-xl bg-emerald-50/60 p-4">
                      <p className="text-xs font-bold uppercase text-emerald-800">
                        Verified Skills to Highlight Now
                      </p>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {(recs.technical_skills.skills_to_highlight_now || []).map((s) => (
                          <span key={s} className="rounded-lg bg-white px-2.5 py-1 text-xs font-medium text-emerald-700">
                            {s}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div className="rounded-xl bg-amber-50/60 p-4">
                      <p className="text-xs font-bold uppercase text-amber-800">
                        Add Only After Acquiring / Verifying
                      </p>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {(recs.technical_skills.skills_to_add_after_learning || []).map((s) => (
                          <span key={s} className="rounded-lg bg-white px-2.5 py-1 text-xs font-medium text-amber-800">
                            {s}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Project Description Improvements */}
              {recs.project_improvements?.length > 0 && (
                <div className="card-surface p-6">
                  <h3 className="mb-4 text-base font-bold text-navy-900">Project Description Improvements</h3>
                  <div className="space-y-4">
                    {recs.project_improvements.map((proj, idx) => (
                      <div key={idx} className="rounded-xl border border-slate-200 p-4">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div>
                            <p className="text-xs text-slate-500">Original: {proj.original_title}</p>
                            <p className="text-sm font-bold text-navy-900">Suggested: {proj.suggested_title}</p>
                          </div>
                          <CopyButton text={`${proj.suggested_title}\n${proj.improved_description}`} />
                        </div>
                        <p className="mt-2 text-xs leading-relaxed text-slate-700">{proj.improved_description}</p>
                        {proj.specific_tip && (
                          <p className="mt-2 text-xs font-medium text-brand-purple">Tip: {proj.specific_tip}</p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* ATS Suggestions & Actionable Recommendations */}
              <div className="grid gap-6 lg:grid-cols-2">
                <div className="card-surface p-6">
                  <h3 className="mb-4 text-base font-bold text-navy-900">ATS-Friendly Resume Checks</h3>
                  <div className="space-y-3">
                    {(recs.ats_suggestions || []).map((ats, idx) => (
                      <div key={idx} className="rounded-xl border border-slate-200 p-3.5 text-xs">
                        <p className="font-bold text-navy-900">{ats.issue}</p>
                        <p className="mt-1 text-slate-500">{ats.why_it_matters}</p>
                        <p className="mt-1.5 font-medium text-emerald-700">Fix: {ats.recommendation}</p>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="card-surface p-6">
                  <h3 className="mb-4 text-base font-bold text-navy-900">Actionable Recommendations</h3>
                  <div className="space-y-3">
                    {(recs.actionable_recommendations || []).map((rec, idx) => (
                      <div key={idx} className="rounded-xl border border-slate-200 p-3.5 text-xs">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-bold text-navy-900">{rec.current_issue}</span>
                          <ImportanceBadge level={rec.priority || 'Medium'} />
                        </div>
                        <p className="mt-1 text-slate-500">{rec.why_it_matters}</p>
                        <p className="mt-1.5 font-medium text-navy-800">Action: {rec.suggested_improvement}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </DashboardLayout>
  );
}
