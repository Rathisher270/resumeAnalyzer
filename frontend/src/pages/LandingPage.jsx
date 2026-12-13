import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  FileSearch,
  Gauge,
  GitCompareArrows,
  Layers,
  Map,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  Upload,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import { useAuth } from '../context/AuthContext';

const FEATURES = [
  {
    icon: FileSearch,
    title: 'AI Resume Analysis',
    desc: 'Extracts your education, skills, projects, internships, and achievements accurately from PDF and DOCX resumes.',
  },
  {
    icon: Target,
    title: 'Intelligent Job Description Matching',
    desc: 'Separates required vs. preferred skills, responsibilities, and experience expectations for any real job post.',
  },
  {
    icon: Gauge,
    title: 'Job Compatibility Score',
    desc: 'Transparent weighted score combining Skill Coverage (50%), Semantic Similarity (30%), and Project Relevance (20%).',
  },
  {
    icon: Layers,
    title: 'Missing Skills Detection',
    desc: 'Distinguishes genuinely missing skills from partially demonstrated skills and explains why each gap matters.',
  },
  {
    icon: Sparkles,
    title: 'Resume Improvement Suggestions',
    desc: 'Provides truthful, copy-ready summary rewrites, project bullet enhancements, and ATS formatting recommendations.',
  },
  {
    icon: Map,
    title: 'Personalized Learning Roadmap',
    desc: 'Generates a week-by-week career growth plan with verified official documentation links and progress tracking.',
  },
  {
    icon: GitCompareArrows,
    title: 'Before & After Resume Comparison',
    desc: 'Upload your improved resume against the exact same job description and measure genuine score gains side by side.',
  },
];

const STEPS = [
  { num: '01', title: 'Upload your resume', desc: 'Drop your PDF or DOCX resume (up to 5 MB) for structured NLP extraction.' },
  { num: '02', title: 'Paste your target job description', desc: 'Add the real role description, job title, and company name.' },
  { num: '03', title: 'Let AI analyze your profile', desc: 'Semantic embeddings and Google Gemini evaluate genuine alignment.' },
  { num: '04', title: 'Discover your match score and skill gaps', desc: 'Review matched, partially matched, and missing skills with explanations.' },
  { num: '05', title: 'Improve your resume and track your progress', desc: 'Apply AI suggestions, follow your learning roadmap, and compare versions.' },
];

export default function LandingPage() {
  const { isAuthenticated } = useAuth();
  const analyzeHref = isAuthenticated ? '/analyze' : '/register';

  return (
    <div className="min-h-screen bg-white text-slate-900">
      <Navbar />

      {/* Hero Section */}
      <section
        id="home"
        className="relative overflow-hidden bg-gradient-to-b from-slate-50 via-white to-white pb-20 pt-14 sm:pt-20"
      >
        <div className="pointer-events-none absolute -top-24 right-0 h-96 w-96 rounded-full bg-brand-purple/10 blur-3xl" />
        <div className="pointer-events-none absolute left-0 top-32 h-80 w-80 rounded-full bg-navy-500/10 blur-3xl" />

        <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
          <div className="lg:col-span-6">
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-violet-200 bg-brand-lightPurple px-3.5 py-1.5 text-xs font-semibold text-brand-purple">
              <BrainCircuit className="h-4 w-4" />
              <span>Your Resume. Your Potential. Your Next Opportunity.</span>
            </div>
            <h1 className="text-4xl font-extrabold tracking-tight text-navy-950 sm:text-5xl lg:leading-[1.1]">
              Unlock Your Career Potential with{' '}
              <span className="bg-gradient-to-r from-navy-800 to-brand-purple bg-clip-text text-transparent">
                AI
              </span>
            </h1>
            <p className="mt-5 text-base leading-relaxed text-slate-600 sm:text-lg">
              Stop guessing whether your resume matches your dream job. Let AI analyze your resume, identify missing
              skills, calculate your job compatibility score, and guide you toward becoming job-ready.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link to={analyzeHref} className="btn-primary px-6 py-3.5 text-base">
                <span>Analyze My Resume</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
              <a href="#features" className="btn-secondary px-6 py-3.5 text-base">
                Explore Features
              </a>
            </div>
            <div className="mt-8 flex flex-wrap items-center gap-6 text-xs font-medium text-slate-500">
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Explainable AI Scoring
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Built for Students &amp; Freshers
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" /> PDF Reports &amp; Roadmaps
              </span>
            </div>
          </div>

          {/* Dashboard Preview Illustration */}
          <div className="lg:col-span-6">
            <div className="rounded-3xl border border-slate-200/90 bg-white p-6 shadow-card">
              <div className="mb-5 flex items-center justify-between border-b border-slate-100 pb-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-brand-purple">
                    Live Analysis Preview
                  </p>
                  <h3 className="text-base font-bold text-navy-900">Python Backend Developer — Match Report</h3>
                </div>
                <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
                  Good Match
                </span>
              </div>

              <div className="grid gap-5 sm:grid-cols-12">
                <div className="flex flex-col items-center justify-center rounded-2xl bg-slate-50 p-5 sm:col-span-5">
                  <div className="relative flex h-28 w-28 items-center justify-center rounded-full border-8 border-brand-purple/20">
                    <div className="flex h-24 w-24 flex-col items-center justify-center rounded-full border-4 border-brand-purple bg-white">
                      <span className="text-2xl font-extrabold text-navy-900">82%</span>
                      <span className="text-[10px] font-medium text-slate-500">Compatibility</span>
                    </div>
                  </div>
                  <p className="mt-3 text-center text-xs font-medium text-slate-600">
                    +24% improvement vs. v1
                  </p>
                </div>

                <div className="space-y-3.5 sm:col-span-7">
                  {[
                    { label: 'Skill Coverage (50%)', value: 86, color: 'bg-navy-800' },
                    { label: 'Semantic Similarity (30%)', value: 79, color: 'bg-brand-purple' },
                    { label: 'Projects & Experience (20%)', value: 77, color: 'bg-indigo-500' },
                  ].map((item) => (
                    <div key={item.label}>
                      <div className="mb-1 flex justify-between text-xs font-semibold text-slate-700">
                        <span>{item.label}</span>
                        <span>{item.value}%</span>
                      </div>
                      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                        <div className={`h-full rounded-full ${item.color}`} style={{ width: `${item.value}%` }} />
                      </div>
                    </div>
                  ))}
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    <span className="rounded-md bg-emerald-50 px-2 py-0.5 text-[11px] font-medium text-emerald-700">
                      ✓ Python
                    </span>
                    <span className="rounded-md bg-emerald-50 px-2 py-0.5 text-[11px] font-medium text-emerald-700">
                      ✓ Flask
                    </span>
                    <span className="rounded-md bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-700">
                      ◐ REST API
                    </span>
                    <span className="rounded-md bg-rose-50 px-2 py-0.5 text-[11px] font-medium text-rose-700">
                      ! Docker
                    </span>
                  </div>
                </div>
              </div>

              <div className="mt-5 flex items-center justify-between rounded-2xl bg-navy-950 px-4 py-3 text-xs text-white">
                <div className="flex items-center gap-2">
                  <TrendingUp className="h-4 w-4 text-emerald-400" />
                  <span>4-Week Learning Roadmap Ready</span>
                </div>
                <span className="font-semibold text-violet-300">PDF Export Included</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Introduction */}
      <section id="about" className="border-y border-slate-100 bg-slate-50/70 py-16">
        <div className="mx-auto max-w-4xl px-4 text-center sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold tracking-tight text-navy-950">
            Smarter Resume Analysis. Better Career Decisions.
          </h2>
          <p className="mt-4 text-base leading-relaxed text-slate-600 sm:text-lg">
            ResumeIQ is an intelligent career assistance platform that helps students and job seekers evaluate their
            resumes against real-world job requirements. Using Artificial Intelligence and Natural Language Processing,
            it identifies skill gaps, evaluates job compatibility, and provides personalized recommendations to improve
            career readiness.
          </p>
          <div className="mt-8 inline-flex items-center gap-2.5 rounded-2xl border border-slate-200 bg-white px-5 py-3 text-xs font-medium text-slate-600 shadow-sm">
            <ShieldCheck className="h-4 w-4 text-brand-purple" />
            <span>
              Privacy-first design: Your uploaded resumes and reports are tied strictly to your account and processed only
              for your analysis.
            </span>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-widest text-brand-purple">Platform Capabilities</p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-navy-950 sm:text-4xl">
              Everything you need to become job-ready
            </h2>
          </div>

          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div
                key={title}
                className="card-surface p-6 transition-all duration-200 hover:-translate-y-0.5 hover:border-brand-purple/30 hover:shadow-card"
              >
                <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-brand-lightPurple text-brand-purple">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-lg font-bold text-navy-900">{title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="bg-navy-950 py-20 text-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-widest text-violet-300">How It Works</p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
              Five transparent steps from upload to interview readiness
            </h2>
          </div>

          <div className="mt-12 grid gap-6 md:grid-cols-5">
            {STEPS.map((step) => (
              <div
                key={step.num}
                className="rounded-2xl border border-navy-800 bg-navy-900/70 p-5 transition hover:border-brand-purple/60"
              >
                <span className="inline-block rounded-lg bg-brand-purple/20 px-2.5 py-1 text-xs font-bold text-violet-300">
                  Step {step.num}
                </span>
                <h3 className="mt-3 text-base font-bold text-white">{step.title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-navy-200">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="py-20">
        <div className="mx-auto max-w-5xl px-4 sm:px-6 lg:px-8">
          <div className="rounded-3xl bg-gradient-to-r from-navy-900 via-navy-800 to-brand-purple p-8 text-center text-white shadow-card sm:p-14">
            <h2 className="text-3xl font-extrabold tracking-tight sm:text-4xl">
              Your Next Opportunity Starts with a Better Resume.
            </h2>
            <p className="mx-auto mt-4 max-w-2xl text-sm text-navy-100 sm:text-base">
              Upload your resume, test it against real job descriptions, close your skill gaps, and measure every
              improvement.
            </p>
            <div className="mt-8 flex justify-center">
              <Link
                to={analyzeHref}
                className="inline-flex items-center gap-2 rounded-xl bg-white px-7 py-3.5 text-sm font-bold text-navy-950 shadow-md transition hover:bg-slate-100"
              >
                <Upload className="h-4 w-4 text-brand-purple" />
                <span>Start Free Analysis</span>
              </Link>
            </div>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-200 bg-white py-8 text-center text-xs text-slate-500">
        <p className="font-semibold text-navy-900">ResumeIQ — AI-Based Resume Analyzer &amp; Job Matcher</p>
        <p className="mt-1">Your Resume. Your Potential. Your Next Opportunity.</p>
      </footer>
    </div>
  );
}
