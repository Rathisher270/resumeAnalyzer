# ResumeIQ — AI-Based Resume Analyzer & Job Matcher

> **Your Resume. Your Potential. Your Next Opportunity.**

ResumeIQ is a full-stack AI-powered career readiness platform designed for college students, fresh graduates, and job seekers. It parses real PDF/DOCX resumes, analyzes target job descriptions using NLP, computes transparent multi-factor job compatibility scores with Sentence Transformers & Scikit-learn, generates contextual explanations and resume improvement suggestions via Google Gemini, builds interactive learning roadmaps with progress tracking, compares before-and-after resume versions, and exports branded PDF reports.

---

## Tech Stack

- **Frontend:** React.js (Vite), Tailwind CSS, Lucide React, Recharts
- **Backend:** Python, Flask, Flask REST API, SQLAlchemy ORM, SQLite
- **AI & NLP:** Google Gemini API (`google-genai`), Sentence Transformers, spaCy, Scikit-learn
- **Document Processing:** PyMuPDF (`fitz`), `python-docx`, ReportLab (PDF export)

---

## Project Structure

```text
ResumeIQ/
├── frontend/               # React + Tailwind SPA
│   ├── src/
│   │   ├── components/     # Reusable UI & chart components
│   │   ├── context/        # Auth & notification context
│   │   ├── hooks/          # Custom React hooks
│   │   ├── layouts/        # Public & authenticated dashboard layouts
│   │   ├── pages/          # Landing, Auth, Dashboard, Analyze, Report, Roadmap, Compare, Profile
│   │   └── services/       # Axios/Fetch API client
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── ai/             # Gemini client, semantic similarity, NLP skill & scoring engine
│   │   ├── models/         # SQLAlchemy ORM models
│   │   ├── routes/         # Flask REST API blueprints
│   │   ├── services/       # Resume parser, JD analyzer, PDF report generator
│   │   └── utils/          # Auth decorators, validators, error handlers
│   ├── tests/              # Pytest unit & integration tests
│   ├── uploads/            # Secure user resume uploads
│   ├── config.py
│   ├── requirements.txt
│   └── run.py
├── .env.example
└── README.md
```

---

## Quick Start

### 1. Configure Environment Variables

Copy `.env.example` to `.env` in the project root (and optionally `backend/.env`):

```bash
cp .env.example .env
```

Set `GEMINI_API_KEY` in `.env` with a valid Google Gemini API key from Google AI Studio.

### 2. Backend Setup

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
python run.py
```

The Flask API starts on `http://localhost:5000`.

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The React app starts on `http://localhost:5173`.

---

## Running Tests

```bash
cd backend
pytest
```

---

## Deployment Notes

- **Backend (Render):** Start command `gunicorn "app:create_app()" --bind 0.0.0.0:$PORT`, configure `SECRET_KEY`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `DATABASE_URL`, and `CORS_ORIGINS`.
- **Frontend (Vercel / Render):** Build command `npm run build`, output directory `dist`, set `VITE_API_BASE_URL` to your deployed backend `/api` URL.
