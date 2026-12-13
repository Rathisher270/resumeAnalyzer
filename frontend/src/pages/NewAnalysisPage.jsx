import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  FileText,
  Briefcase,
  AlertCircle,
  CheckCircle2,
  User,
  GraduationCap,
  Code2,
  FolderGit2,
  Award,
} from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import FileDropzone from '../components/FileDropzone';
import { analysisAPI, getApiErrorMessage, resumeAPI } from '../services/api';

export default function NewAnalysisPage() {
  const navigate = useNavigate();

  const [existingResumes, setExistingResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadError, setUploadError] = useState('');

  const [jobTitle, setJobTitle] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [description, setDescription] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [analyzeError, setAnalyzeError] = useState('');

  useEffect(() => {
    (async () => {
      try {
        const { data } = await resumeAPI.history();
        setExistingResumes(data.resumes || []);
      } catch {
        // Ignore silent history fetch error
      }
    })();
  }, []);

  const handleFileUpload = async (file) => {
    setUploadError('');
    setUploading(true);
    setUploadProgress(0);
    try {
      const { data } = await resumeAPI.upload(file, (evt) => {
        if (evt.total) {
          setUploadProgress(Math.round((evt.loaded / evt.total) * 100));
        }
      });
      setSelectedResume(data.resume);
      setExistingResumes((prev) => [data.resume, ...prev.filter((r) => r.id !== data.resume.id)]);
    } catch (err) {
      setUploadError(getApiErrorMessage(err, 'Failed to upload or parse resume.'));
    } finally {
      setUploading(false);
    }
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setAnalyzeError('');

    if (!selectedResume) {
      setAnalyzeError('Please upload or select a resume before starting analysis.');
      return;
    }
    if (description.trim().length < 50) {
      setAnalyzeError('Please paste the complete job description (at least 50 characters).');
      return;
    }

    setAnalyzing(true);
    try {
      const { data } = await analysisAPI.analyze({
        resume_id: selectedResume.id,
        job_title: jobTitle.trim(),
        company_name: companyName.trim(),
        description: description.trim(),
      });
      navigate(`/reports/${data.report.id}`);
    } catch (err) {
      setAnalyzeError(getApiErrorMessage(err, 'Unable to complete resume analysis.'));
    } finally {
      setAnalyzing(false);
    }
  };

  const parsed = selectedResume?.parsed_data;

  return (
    <DashboardLayout
      title="New Resume Analysis"
      subtitle="Upload your resume and paste a real target job description for explainable AI matching"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Step 1: Resume Upload Module */}
        <div className="space-y-6 lg:col-span-6">
          <div className="card-surface p-6">
            <div className="mb-4 flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-navy-50 text-navy-800">
                <FileText className="h-5 w-5" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-navy-900">Upload Your Resume</h2>
                <p className="text-xs text-slate-500">
                  Upload your latest resume so our AI engine can understand your qualifications, skills, projects, and
                  experience.
                </p>
              </div>
            </div>

            <FileDropzone
              onFileSelected={handleFileUpload}
              uploadedResume={selectedResume}
              onClear={() => setSelectedResume(null)}
              uploading={uploading}
              uploadProgress={uploadProgress}
              error={uploadError}
            />

            {existingResumes.length > 0 && !selectedResume && (
              <div className="mt-5 border-t border-slate-100 pt-4">
                <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Or reuse a previously uploaded resume
                </p>
                <div className="max-h-40 space-y-2 overflow-y-auto">
                  {existingResumes.slice(0, 5).map((res) => (
                    <button
                      key={res.id}
                      type="button"
                      onClick={() => setSelectedResume(res)}
                      className="flex w-full items-center justify-between rounded-xl border border-slate-200 px-3.5 py-2.5 text-left text-xs transition hover:border-brand-purple hover:bg-brand-lightPurple/30"
                    >
                      <span className="font-semibold text-navy-900">
                        {res.filename} (v{res.version_number})
                      </span>
                      <span className="text-slate-500">
                        {new Date(res.uploaded_at).toLocaleDateString()}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Extracted Candidate Information Preview */}
          {parsed && (
            <div className="card-surface p-6">
              <div className="mb-4 flex items-center justify-between">
                <h3 className="text-sm font-bold text-navy-900">Extracted Resume Structure</h3>
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700">
                  <CheckCircle2 className="h-3.5 w-3.5" /> Verified from document
                </span>
              </div>

              <div className="grid gap-3 text-xs sm:grid-cols-2">
                <div className="rounded-xl bg-slate-50 p-3">
                  <div className="flex items-center gap-1.5 font-semibold text-navy-800">
                    <User className="h-3.5 w-3.5 text-brand-purple" /> Candidate
                  </div>
                  <p className="mt-1 text-slate-700">{parsed.candidate_name || 'Not detected'}</p>
                  <p className="text-slate-500">{parsed.email || 'No email detected'}</p>
                  {parsed.phone && <p className="text-slate-500">{parsed.phone}</p>}
                </div>

                <div className="rounded-xl bg-slate-50 p-3">
                  <div className="flex items-center gap-1.5 font-semibold text-navy-800">
                    <GraduationCap className="h-3.5 w-3.5 text-brand-purple" /> Education
                  </div>
                  <p className="mt-1 line-clamp-3 text-slate-600">
                    {parsed.educational_qualifications?.length
                      ? parsed.educational_qualifications[0]
                      : 'Not specified'}
                  </p>
                </div>
              </div>

              <div className="mt-4 space-y-3 text-xs">
                <div>
                  <p className="mb-1.5 flex items-center gap-1.5 font-semibold text-navy-800">
                    <Code2 className="h-3.5 w-3.5 text-brand-purple" /> Detected Technical Skills (
                    {parsed.technical_skills?.length || 0})
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {parsed.technical_skills?.length ? (
                      parsed.technical_skills.map((sk) => (
                        <span
                          key={sk}
                          className="rounded-lg border border-navy-100 bg-navy-50 px-2 py-0.5 font-medium text-navy-800"
                        >
                          {sk}
                        </span>
                      ))
                    ) : (
                      <span className="text-slate-400">No explicit technical skills detected.</span>
                    )}
                  </div>
                </div>

                <div className="grid gap-2 sm:grid-cols-3">
                  <div className="rounded-xl border border-slate-100 p-2.5">
                    <p className="flex items-center gap-1 font-semibold text-slate-700">
                      <FolderGit2 className="h-3.5 w-3.5 text-brand-purple" /> Projects
                    </p>
                    <p className="mt-0.5 text-slate-500">{parsed.projects?.length || 0} found</p>
                  </div>
                  <div className="rounded-xl border border-slate-100 p-2.5">
                    <p className="flex items-center gap-1 font-semibold text-slate-700">
                      <Briefcase className="h-3.5 w-3.5 text-brand-purple" /> Exp / Internships
                    </p>
                    <p className="mt-0.5 text-slate-500">
                      {(parsed.work_experience?.length || 0) + (parsed.internships?.length || 0)} entries
                    </p>
                  </div>
                  <div className="rounded-xl border border-slate-100 p-2.5">
                    <p className="flex items-center gap-1 font-semibold text-slate-700">
                      <Award className="h-3.5 w-3.5 text-brand-purple" /> Certifications
                    </p>
                    <p className="mt-0.5 text-slate-500">{parsed.certifications?.length || 0} listed</p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Step 2: Job Description Input Module */}
        <div className="lg:col-span-6">
          <form onSubmit={handleAnalyze} className="card-surface p-6">
            <div className="mb-4 flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-lightPurple text-brand-purple">
                <Briefcase className="h-5 w-5" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-navy-900">Enter Your Target Job Description</h2>
                <p className="text-xs text-slate-500">
                  Paste the complete job description of the role you want to apply for. Our AI will identify its
                  requirements and compare them with your resume.
                </p>
              </div>
            </div>

            {analyzeError && (
              <div className="mb-4 flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-3 text-xs font-medium text-rose-700">
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{analyzeError}</span>
              </div>
            )}

            <div className="space-y-4">
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                    Job Title (Optional)
                  </label>
                  <input
                    type="text"
                    className="input-field"
                    placeholder="e.g., Junior Python Developer"
                    value={jobTitle}
                    onChange={(e) => setJobTitle(e.target.value)}
                  />
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                    Company Name (Optional)
                  </label>
                  <input
                    type="text"
                    className="input-field"
                    placeholder="e.g., Acme Software"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                  />
                </div>
              </div>

              <div>
                <div className="mb-1.5 flex items-center justify-between">
                  <label className="text-xs font-semibold uppercase tracking-wide text-slate-600">
                    Job Description <span className="text-rose-500">*</span>
                  </label>
                  <span
                    className={`text-xs font-medium ${
                      description.trim().length < 50 ? 'text-amber-600' : 'text-emerald-600'
                    }`}
                  >
                    {description.length.toLocaleString()} / 25,000 chars
                  </span>
                </div>
                <textarea
                  rows={12}
                  required
                  className="input-field resize-y font-sans leading-relaxed"
                  placeholder="Paste the complete real job description here (responsibilities, required technical skills, preferred qualifications, experience level)..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                />
                <p className="mt-1.5 text-[11px] text-slate-500">
                  Minimum 50 characters required. Include skills, responsibilities, and qualifications for best results.
                </p>
              </div>

              <button
                type="submit"
                disabled={analyzing || uploading}
                className="btn-primary w-full py-3.5 text-base"
              >
                <Sparkles className="h-4 w-4" />
                <span>{analyzing ? 'Analyzing Resume & Job Match...' : 'Analyze My Resume'}</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </DashboardLayout>
  );
}
