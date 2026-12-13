import json
import logging
from typing import Any, Dict, List
from flask import current_app
from google import genai
from google.genai import types
from app.ai.verified_resources import get_verified_resources_for_skill

logger = logging.getLogger(__name__)


class GeminiServiceError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _get_client() -> tuple[genai.Client, str]:
    api_key = current_app.config.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your-google-gemini-api-key-here":
        raise GeminiServiceError(
            "Google Gemini API key is not configured. Please set GEMINI_API_KEY in your .env file.",
            status_code=503,
        )
    model = current_app.config.get("GEMINI_MODEL", "gemini-2.5-flash") or "gemini-2.5-flash"
    return genai.Client(api_key=api_key), model


def _call_gemini_json(prompt: str, temperature: float = 0.25) -> Dict[str, Any]:
    client, model = _get_client()
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                response_mime_type="application/json",
            ),
        )
        raw_text = (response.text or "").strip()
        if not raw_text:
            raise GeminiServiceError(
                "Gemini API returned an empty response. Please try again.",
                status_code=502,
            )
        return json.loads(raw_text)
    except GeminiServiceError:
        raise
    except json.JSONDecodeError as exc:
        logger.error("Gemini JSON parse error: %s", exc)
        raise GeminiServiceError(
            "Gemini returned an invalid structured response. Please retry.",
            status_code=502,
        ) from exc
    except Exception as exc:
        err_str = str(exc)
        lowered = err_str.lower()
        logger.error("Gemini API failure: %s", err_str)
        if "429" in err_str or "quota" in lowered or "resource_exhausted" in lowered:
            raise GeminiServiceError(
                "Gemini API quota exceeded. Please wait a moment or check your Google AI Studio quota.",
                status_code=429,
            ) from exc
        if "401" in err_str or "403" in err_str or "api key" in lowered or "invalid" in lowered:
            raise GeminiServiceError(
                "Gemini API authentication failed. Please verify your GEMINI_API_KEY in .env.",
                status_code=503,
            ) from exc
        if "connect" in lowered or "timeout" in lowered or "network" in lowered:
            raise GeminiServiceError(
                "Network error while contacting Gemini API. Please check your internet connection.",
                status_code=503,
            ) from exc
        raise GeminiServiceError(
            "Gemini AI service is temporarily unavailable. Please try again shortly.",
            status_code=502,
        ) from exc


def generate_analysis_narrative(
    resume_text: str,
    resume_parsed: Dict,
    jd_parsed: Dict,
    scoring_result: Dict,
) -> Dict[str, Any]:
    """Use Gemini to explain the calculated score, gaps, and priorities without altering numbers."""
    matched = [s["name"] for s in scoring_result.get("matched_skills", [])]
    missing = [f"{s['name']} ({s['importance']})" for s in scoring_result.get("missing_skills", [])]
    partial = [f"{s['name']} (related: {s['related_resume_skill']})" for s in scoring_result.get("partial_skills", [])]

    prompt = f"""
You are a senior career advisor and technical recruiter explaining an automated resume analysis to a job candidate.
STRICT GROUNDING RULES:
- Use ONLY facts present in the candidate resume and job description below.
- Do NOT invent qualifications, experience, metrics, or skills the candidate does not have.
- Keep the calculated scores exact as given; explain why those scores occurred.

Calculated Scores:
- Overall Match Score: {scoring_result['overall_score']}% ({scoring_result['match_category']})
- Skill Coverage: {scoring_result['skill_score']}%
- Semantic Similarity: {scoring_result['semantic_score']}%
- Project & Experience Relevance: {scoring_result['experience_score']}%

Target Role: {jd_parsed.get('job_title', 'Target Role')}
Company: {jd_parsed.get('company_name', 'Not specified')}
Matched Skills: {', '.join(matched) or 'None'}
Partially Matched Skills: {', '.join(partial) or 'None'}
Missing Skills: {', '.join(missing) or 'None'}

Resume Excerpt (first 2500 chars):
{resume_text[:2500]}

Return a JSON object with this exact schema:
{{
  "short_explanation": "2 concise sentences explaining the overall score and match category.",
  "overall_suitability": "2-3 sentences evaluating overall readiness for this specific role.",
  "strongest_matching_areas": ["bullet 1", "bullet 2", "bullet 3"],
  "major_skill_gaps": ["bullet 1", "bullet 2", "bullet 3"],
  "improvement_priorities": ["priority 1", "priority 2", "priority 3"]
}}
"""
    return _call_gemini_json(prompt, temperature=0.2)


def generate_resume_improvements(
    resume_text: str,
    resume_parsed: Dict,
    jd_text: str,
    jd_parsed: Dict,
    scoring_result: Dict,
) -> Dict[str, Any]:
    """Generate grounded, copyable AI resume improvement suggestions."""
    missing = [s["name"] for s in scoring_result.get("missing_skills", [])]
    partial = [s["name"] for s in scoring_result.get("partial_skills", [])]
    matched = [s["name"] for s in scoring_result.get("matched_skills", [])]

    prompt = f"""
You are an expert ATS resume coach and technical hiring manager.
STRICT HONESTY RULES:
- Base every suggestion strictly on the ACTUAL resume content and target job description below.
- NEVER fabricate experience, metrics, job titles, certifications, or technologies the candidate has not used.
- For technical skills not yet on the resume, clearly separate skills to highlight NOW vs verified skills to add ONLY AFTER acquiring them.
- For project improvements, refine clarity and highlight existing technologies; suggest adding measurable outcomes ONLY as guidance (e.g. "[add benchmark if measured]") rather than inventing numbers.

Target Role: {jd_parsed.get('job_title', 'Target Role')}
Candidate Current Summary: {resume_parsed.get('summary') or 'No summary section found'}
Candidate Technical Skills: {', '.join(resume_parsed.get('technical_skills', []))}
Candidate Projects: {json.dumps(resume_parsed.get('projects', []))}
ATS Signals: {json.dumps(resume_parsed.get('ats_signals', {}))}
Matched Skills: {', '.join(matched)}
Partially Matched Skills: {', '.join(partial)}
Missing Skills: {', '.join(missing)}

Full Resume Text (first 3200 chars):
{resume_text[:3200]}

Target Job Description (first 2200 chars):
{jd_text[:2200]}

Return valid JSON with this exact schema:
{{
  "professional_summary": {{
    "current_assessment": "Brief assessment of existing summary (or note that it is missing).",
    "improved_summary": "A truthful, compelling 2-4 sentence professional summary tailored to the target role using only real candidate skills/projects."
  }},
  "technical_skills": {{
    "skills_to_highlight_now": ["Existing verified skills relevant to this job to move to the top"],
    "skills_to_add_after_learning": ["Missing skills the candidate should learn before adding"],
    "organization_tip": "How to group and format the skills section cleanly for ATS."
  }},
  "project_improvements": [
    {{
      "original_title": "Project title from resume (or 'General Project Guidance' if none)",
      "suggested_title": "Clearer, impact-oriented project title",
      "improved_description": "Stronger action-verb bullet points grounded in actual project details.",
      "relevant_technologies": ["Only technologies genuinely relevant to this project"],
      "specific_tip": "How to better highlight responsibilities or measurable results if tracked."
    }}
  ],
  "ats_suggestions": [
    {{
      "issue": "Detected ATS formatting/section/keyword issue",
      "why_it_matters": "Impact on ATS parsing or recruiter review",
      "recommendation": "Exact fix to apply"
    }}
  ],
  "actionable_recommendations": [
    {{
      "current_issue": "Specific weakness in current resume",
      "why_it_matters": "Why recruiters or ATS care for this role",
      "suggested_improvement": "Concrete action to take",
      "priority": "Critical | High | Medium | Low"
    }}
  ]
}}
"""
    return _call_gemini_json(prompt, temperature=0.25)


def generate_learning_roadmap_ai(
    jd_parsed: Dict,
    resume_parsed: Dict,
    scoring_result: Dict,
    experience_level: str = "fresher",
) -> Dict[str, Any]:
    """Generate a structured weekly learning roadmap and attach verified official resource URLs."""
    missing = scoring_result.get("missing_skills", [])
    partial = scoring_result.get("partial_skills", [])
    current_skills = resume_parsed.get("technical_skills", [])

    gap_list = [
        f"{s['name']} (Missing - {s['importance']})" for s in missing
    ] + [
        f"{s['name']} (Partial - related: {s['related_resume_skill']})" for s in partial
    ]

    if not gap_list:
        gap_list = [
            f"{sk} (Deepen mastery)"
            for sk in jd_parsed.get("required_technical_skills", [])[:3]
        ] or ["System Design & Portfolio Polish"]

    prompt = f"""
You are a technical mentor designing a practical, step-by-step career growth plan for a {experience_level} candidate.
Target Role: {jd_parsed.get('job_title', 'Target Role')}
Candidate's Existing Skills: {', '.join(current_skills) or 'Beginner fundamentals'}
Skill Gaps to Address (ordered by importance): {', '.join(gap_list)}

Build a structured multi-week learning roadmap (3 to 6 weeks depending on gap count).
Do NOT include made-up URLs; we will attach verified documentation URLs programmatically.

Return valid JSON with this exact schema:
{{
  "roadmap_title": "Personalized Learning Plan for {jd_parsed.get('job_title', 'Target Role')}",
  "overview": "2 sentence overview of the progression strategy.",
  "estimated_total_duration": "e.g., 4 Weeks",
  "weeks": [
    {{
      "week_number": 1,
      "week_label": "Week 1",
      "focus_skill": "Exact skill name from gap list",
      "module_title": "Clear module title",
      "learning_objective": "What the candidate will be able to build/do after this week",
      "difficulty_level": "Beginner | Intermediate | Advanced",
      "estimated_duration": "e.g., 8-10 hours",
      "topics": ["Topic 1", "Topic 2", "Topic 3", "Topic 4"],
      "practical_exercises": ["Hands-on exercise 1", "Hands-on exercise 2"],
      "mini_project": "Concrete mini-project applying this skill to the target role"
    }}
  ]
}}
"""
    roadmap = _call_gemini_json(prompt, temperature=0.25)

    # Attach verified real learning URLs strictly from VERIFIED_RESOURCES
    for week in roadmap.get("weeks", []):
        skill = week.get("focus_skill", "")
        week["resources"] = get_verified_resources_for_skill(skill)

    return roadmap


def generate_comparison_explanation(
    original_report: Dict,
    updated_report: Dict,
    newly_matched: List[str],
    remaining_missing: List[str],
) -> str:
    """Use Gemini to explain the genuine causes of score change between resume versions."""
    prompt = f"""
You are an objective career analyst comparing two versions of a candidate's resume against the EXACT same job description.
Original Overall Score: {original_report['overall_score']}% (Skill: {original_report['skill_score']}%, Semantic: {original_report['semantic_score']}%, Experience: {original_report['experience_score']}%)
Updated Overall Score: {updated_report['overall_score']}% (Skill: {updated_report['skill_score']}%, Semantic: {updated_report['semantic_score']}%, Experience: {updated_report['experience_score']}%)
Newly Matched Skills: {', '.join(newly_matched) or 'None'}
Remaining Missing Skills: {', '.join(remaining_missing) or 'None'}

Return JSON:
{{
  "explanation": "2-4 clear, honest sentences explaining what caused the score change (or lack thereof) based strictly on the metrics above."
}}
"""
    result = _call_gemini_json(prompt, temperature=0.2)
    return result.get("explanation", "")
