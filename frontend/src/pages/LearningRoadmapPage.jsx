import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  Map,
  CheckSquare,
  Square,
  ExternalLink,
  Clock,
  BookOpen,
  Wrench,
  Sparkles,
  RefreshCw,
} from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { analysisAPI, getApiErrorMessage, learningAPI } from '../services/api';

export default function LearningRoadmapPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const requestedRoadmapId = searchParams.get('roadmapId');

  const [roadmaps, setRoadmaps] = useState([]);
  const [reports, setReports] = useState([]);
  const [activeRoadmap, setActiveRoadmap] = useState(null);
  const [selectedAnalysisId, setSelectedAnalysisId] = useState('');
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    try {
      const [rmRes, repRes] = await Promise.all([learningAPI.history(), analysisAPI.history()]);
      const rmList = rmRes.data.roadmaps || [];
      const repList = repRes.data.reports || [];
      setRoadmaps(rmList);
      setReports(repList);

      if (requestedRoadmapId) {
        const match = rmList.find((r) => String(r.id) === String(requestedRoadmapId));
        setActiveRoadmap(match || rmList[0] || null);
      } else {
        setActiveRoadmap(rmList[0] || null);
      }
      if (repList.length > 0 && !selectedAnalysisId) {
        setSelectedAnalysisId(String(repList[0].id));
      }
    } catch (err) {
      setError(getApiErrorMessage(err, 'Unable to load learning roadmaps.'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requestedRoadmapId]);

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!selectedAnalysisId) return;
    setError('');
    setGenerating(true);
    try {
      const { data } = await learningAPI.generate(Number(selectedAnalysisId), true);
      const created = data.roadmap;
      setRoadmaps((prev) => [created, ...prev.filter((r) => r.id !== created.id)]);
      setActiveRoadmap(created);
      setSearchParams({ roadmapId: String(created.id) });
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to generate personalized learning roadmap.'));
    } finally {
      setGenerating(false);
    }
  };

  const handleToggleTopic = async (item) => {
    const nextStatus = !item.completion_status;
    try {
      const { data } = await learningAPI.updateProgress(item.id, nextStatus);
      setActiveRoadmap((prev) => {
        if (!prev) return prev;
        return {
          ...prev,
          progress: data.progress,
          progress_items: prev.progress_items.map((pi) =>
            pi.id === item.id ? { ...pi, completion_status: nextStatus } : pi
          ),
        };
      });
      setRoadmaps((prev) =>
        prev.map((rm) =>
          rm.id === activeRoadmap.id
            ? {
                ...rm,
                progress: data.progress,
                progress_items: rm.progress_items.map((pi) =>
                  pi.id === item.id ? { ...pi, completion_status: nextStatus } : pi
                ),
              }
            : rm
        )
      );
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not update topic progress.'));
    }
  };

  const rmData = activeRoadmap?.roadmap || {};
  const progressItems = activeRoadmap?.progress_items || [];
  const pendingSkills = Array.from(
    new Set(progressItems.filter((i) => !i.completion_status && i.skill_name).map((i) => i.skill_name))
  );

  return (
    <DashboardLayout
      title="Your Personalized Career Growth Plan"
      subtitle="Structured weekly skill-building roadmap with verified free resources and progress tracking"
    >
      {/* Generator & Selector Bar */}
      <div className="card-surface mb-6 p-5">
        <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
          {roadmaps.length > 0 && (
            <div className="flex-1">
              <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
                Active Learning Roadmap
              </label>
              <select
                className="input-field max-w-md"
                value={activeRoadmap?.id || ''}
                onChange={(e) => {
                  const chosen = roadmaps.find((r) => String(r.id) === e.target.value);
                  setActiveRoadmap(chosen || null);
                  if (chosen) setSearchParams({ roadmapId: String(chosen.id) });
                }}
              >
                {roadmaps.map((rm) => (
                  <option key={rm.id} value={rm.id}>
                    {rm.job_title} ({rm.progress}% complete)
                  </option>
                ))}
              </select>
            </div>
          )}

          {reports.length > 0 && (
            <form onSubmit={handleGenerate} className="flex flex-wrap items-end gap-3">
              <div>
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Generate Plan From Report
                </label>
                <select
                  className="input-field min-w-[230px]"
                  value={selectedAnalysisId}
                  onChange={(e) => setSelectedAnalysisId(e.target.value)}
                >
                  {reports.map((rep) => (
                    <option key={rep.id} value={rep.id}>
                      {rep.job_title} ({rep.overall_score}%)
                    </option>
                  ))}
                </select>
              </div>
              <button type="submit" disabled={generating} className="btn-primary">
                <RefreshCw className={`h-4 w-4 ${generating ? 'animate-spin' : ''}`} />
                <span>{generating ? 'Generating...' : 'Generate Roadmap'}</span>
              </button>
            </form>
          )}
        </div>
      </div>

      {error && (
        <div className="mb-6 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="card-surface p-12 text-center text-sm text-slate-500">Loading learning roadmaps...</div>
      ) : !activeRoadmap ? (
        <div className="card-surface p-12 text-center">
          <Map className="mx-auto h-10 w-10 text-brand-purple" />
          <h3 className="mt-3 text-base font-bold text-navy-900">No learning roadmap generated yet</h3>
          <p className="mx-auto mt-1 max-w-md text-xs text-slate-500">
            {reports.length > 0
              ? 'Select one of your analysis reports above and click Generate Roadmap to build a custom plan.'
              : 'Complete a resume analysis first so ResumeIQ can identify your skill gaps and generate a growth plan.'}
          </p>
          {reports.length === 0 && (
            <Link to="/analyze" className="btn-primary mt-5">
              Start New Analysis
            </Link>
          )}
        </div>
      ) : (
        <div className="space-y-6">
          {/* Progress Overview Card */}
          <div className="card-surface p-6">
            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div>
                <div className="inline-flex items-center gap-1.5 rounded-full bg-brand-lightPurple px-3 py-1 text-xs font-semibold text-brand-purple">
                  <Sparkles className="h-3.5 w-3.5" /> {rmData.estimated_total_duration || 'Multi-Week Plan'}
                </div>
                <h2 className="mt-2 text-xl font-bold text-navy-950">
                  {rmData.roadmap_title || `Learning Plan for ${activeRoadmap.job_title}`}
                </h2>
                <p className="mt-1 text-sm text-slate-600">{rmData.overview}</p>
              </div>
              <div className="shrink-0 rounded-2xl bg-slate-50 px-5 py-4 text-center">
                <p className="text-2xl font-extrabold text-brand-purple">{activeRoadmap.progress}%</p>
                <p className="text-xs font-medium text-slate-500">Overall Progress</p>
              </div>
            </div>

            <div className="mt-4 h-3 w-full overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-gradient-to-r from-navy-800 to-brand-purple transition-all duration-300"
                style={{ width: `${activeRoadmap.progress}%` }}
              />
            </div>

            {pendingSkills.length > 0 && (
              <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
                <span className="font-semibold text-slate-600">Pending Skills:</span>
                {pendingSkills.map((sk) => (
                  <span
                    key={sk}
                    className="rounded-lg border border-amber-200 bg-amber-50 px-2.5 py-0.5 font-medium text-amber-800"
                  >
                    {sk}
                  </span>
                ))}
              </div>
            )}
          </div>

          {/* Weekly Modules */}
          <div className="space-y-5">
            {(rmData.weeks || []).map((week, idx) => {
              const weekLabel = week.week_label || `Week ${week.week_number || idx + 1}`;
              const weekTopics = progressItems.filter(
                (pi) => pi.week_label === weekLabel && pi.skill_name === week.focus_skill
              );
              const displayItems =
                weekTopics.length > 0
                  ? weekTopics
                  : (week.topics || []).map((t, i) => ({ id: `${idx}-${i}`, topic: t, synthetic: true }));

              return (
                <div key={idx} className="card-surface p-6">
                  <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="rounded-lg bg-navy-900 px-2.5 py-1 text-xs font-bold text-white">
                          {weekLabel}
                        </span>
                        <span className="rounded-lg bg-brand-lightPurple px-2.5 py-1 text-xs font-semibold text-brand-purple">
                          {week.focus_skill}
                        </span>
                        <span className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                          {week.difficulty_level || 'Intermediate'}
                        </span>
                      </div>
                      <h3 className="mt-2.5 text-lg font-bold text-navy-900">
                        {week.module_title || week.focus_skill}
                      </h3>
                      <p className="mt-1 text-xs text-slate-600">{week.learning_objective}</p>
                    </div>
                    <span className="inline-flex items-center gap-1.5 rounded-xl bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700">
                      <Clock className="h-3.5 w-3.5 text-brand-purple" />
                      {week.estimated_duration || '6-8 hours'}
                    </span>
                  </div>

                  <div className="mt-4 grid gap-6 lg:grid-cols-12">
                    {/* Interactive Topics Checklist */}
                    <div className="lg:col-span-5">
                      <h4 className="mb-2.5 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-navy-800">
                        <BookOpen className="h-4 w-4 text-brand-purple" /> Topics to Study (Click to track)
                      </h4>
                      <div className="space-y-2">
                        {displayItems.map((item) => (
                          <button
                            key={item.id}
                            type="button"
                            disabled={item.synthetic}
                            onClick={() => !item.synthetic && handleToggleTopic(item)}
                            className={`flex w-full items-center gap-2.5 rounded-xl border px-3 py-2 text-left text-xs transition ${
                              item.completion_status
                                ? 'border-emerald-200 bg-emerald-50/70 text-emerald-900 line-through'
                                : 'border-slate-200 bg-white text-slate-700 hover:border-brand-purple/40'
                            }`}
                          >
                            {item.completion_status ? (
                              <CheckSquare className="h-4 w-4 shrink-0 text-emerald-600" />
                            ) : (
                              <Square className="h-4 w-4 shrink-0 text-slate-400" />
                            )}
                            <span>{item.topic}</span>
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Exercises + Mini Project + Verified Resources */}
                    <div className="space-y-4 lg:col-span-7">
                      {week.practical_exercises?.length > 0 && (
                        <div>
                          <h4 className="mb-1.5 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-navy-800">
                            <Wrench className="h-4 w-4 text-brand-purple" /> Practical Exercises
                          </h4>
                          <ul className="space-y-1 text-xs text-slate-600">
                            {week.practical_exercises.map((ex, i) => (
                              <li key={i}>• {ex}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {week.mini_project && (
                        <div className="rounded-xl border border-violet-200 bg-brand-lightPurple/40 p-3.5">
                          <p className="text-xs font-bold text-brand-purple">Mini-Project Suggestion</p>
                          <p className="mt-1 text-xs leading-relaxed text-navy-900">{week.mini_project}</p>
                        </div>
                      )}

                      {week.resources?.length > 0 && (
                        <div>
                          <p className="mb-2 text-xs font-bold uppercase tracking-wide text-navy-800">
                            Verified Free Learning Resources
                          </p>
                          <div className="flex flex-wrap gap-2">
                            {week.resources.map((res, rIdx) => (
                              <a
                                key={rIdx}
                                href={res.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-navy-800 transition hover:border-brand-purple hover:text-brand-purple"
                              >
                                <span>
                                  {res.title} ({res.platform})
                                </span>
                                <ExternalLink className="h-3.5 w-3.5" />
                              </a>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
