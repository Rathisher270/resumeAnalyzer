import re
from typing import Dict, List, Set
from app.ai.semantic_engine import compute_semantic_similarity
from app.ai.skill_taxonomy import (
    RELATED_SKILL_MAP,
    extract_skills_from_text,
    get_skill_category,
)

DEFAULT_THRESHOLDS = {
    "excellent": 85,
    "good": 70,
    "moderate": 50,
}


def classify_match_score(score: float, thresholds: Dict[str, int] | None = None) -> str:
    t = thresholds or DEFAULT_THRESHOLDS
    if score >= t.get("excellent", 85):
        return "Excellent Match"
    if score >= t.get("good", 70):
        return "Good Match"
    if score >= t.get("moderate", 50):
        return "Moderate Match"
    return "Needs Improvement"


def _skill_has_substantive_context(skill_name: str, resume_parsed: Dict, resume_text: str) -> tuple[bool, str]:
    """Verify a skill appears in meaningful resume sections rather than negated or isolated fluff."""
    locations = resume_parsed.get("skill_locations", {}).get(skill_name, [])
    # Check for explicit negation near the skill mention
    negation_re = re.compile(
        rf"\b(?:no|without|lack(?:ing)?|want to learn|planning to learn)\s+(?:\w+\s+){{0,3}}{re.escape(skill_name)}\b",
        re.IGNORECASE,
    )
    if negation_re.search(resume_text):
        return False, "Mentioned only as something not yet acquired"

    substantive_sections = {"Skills", "Projects", "Experience", "Internships", "Certifications", "Summary"}
    if any(loc in substantive_sections for loc in locations):
        return True, ", ".join(locations)
    if locations:
        return True, ", ".join(locations)
    return False, "Resume Body"


def _build_missing_reason_and_advice(
    skill_name: str,
    category: str,
    importance: str,
    jd_parsed: Dict,
    resume_parsed: Dict,
) -> Dict:
    resume_skills_lower = {s.lower() for s in resume_parsed.get("technical_skills", [])}
    job_title = jd_parsed.get("job_title", "target role")

    # Check if candidate has adjacent skills in same category
    same_cat_skills = [
        s["name"]
        for s in resume_parsed.get("skills_detailed", [])
        if s["category"] == category
    ]
    if same_cat_skills:
        why_missing = (
            f"Not explicitly listed or demonstrated in your resume, though you have related {category.lower()} experience ({', '.join(same_cat_skills[:3])}). "
            "If you have used it in coursework or projects, add concrete project bullets showing it."
        )
        gap_type = "Undemonstrated or Implicit"
    else:
        why_missing = (
            f"No explicit mention or project evidence of {skill_name} was found in your skills, projects, internships, or experience sections."
        )
        gap_type = "Genuinely Missing"

    acquisition_advice = (
        f"Study core {skill_name} concepts, complete hands-on exercises, and build a small portfolio project or feature using {skill_name} that directly reflects {job_title} workflows."
    )

    if importance in {"Critical", "High"}:
        job_req_expl = f"Explicitly listed as a core technical requirement for {job_title}."
    else:
        job_req_expl = f"Listed as a preferred or supporting skill for {job_title}."

    return {
        "name": skill_name,
        "category": category,
        "importance": importance,
        "gap_type": gap_type,
        "job_requirement_explanation": job_req_expl,
        "why_not_found": why_missing,
        "suggested_acquisition": acquisition_advice,
    }


def _evaluate_project_and_experience_relevance(
    resume_parsed: Dict,
    jd_parsed: Dict,
    required_set: Set[str],
    preferred_set: Set[str],
) -> Dict:
    projects = resume_parsed.get("projects", [])
    work_exp = resume_parsed.get("work_experience", [])
    internships = resume_parsed.get("internships", [])
    certifications = resume_parsed.get("certifications", [])
    is_entry_level = jd_parsed.get("is_entry_level", True)

    target_skills = required_set | preferred_set

    # 1. Project relevance (0-100)
    if not projects:
        project_score = 15.0 if (work_exp or internships) else 0.0
    else:
        proj_scores: List[float] = []
        for proj in projects:
            proj_techs = set(proj.get("technologies", []))
            desc_words = len(proj.get("description", "").split())
            if target_skills:
                overlap = len(proj_techs & target_skills)
                relevance_ratio = min(1.0, overlap / max(1, min(len(target_skills), 4)))
            else:
                relevance_ratio = 0.6 if proj_techs else 0.3
            depth_bonus = 0.25 if desc_words >= 18 else (0.15 if desc_words >= 8 else 0.05)
            proj_scores.append(min(100.0, (relevance_ratio * 75.0) + (depth_bonus * 100.0)))
        # Average of top 3 projects so extra unrelated projects don't dilute strong ones
        proj_scores.sort(reverse=True)
        project_score = sum(proj_scores[:3]) / len(proj_scores[:3])

    # 2. Experience & Internship relevance (0-100)
    exp_text = " ".join(work_exp + internships)
    exp_skills = {s["name"] for s in extract_skills_from_text(exp_text)}
    has_work_history = bool(work_exp or internships)
    if has_work_history:
        if target_skills:
            exp_overlap = len(exp_skills & target_skills)
            base_exp = 45.0 + min(55.0, (exp_overlap / max(1, min(len(target_skills), 4))) * 55.0)
        else:
            base_exp = 75.0
        exp_subscore = min(100.0, base_exp)
    else:
        # Fair handling for freshers applying to entry-level roles: do not penalize 0 work history
        if is_entry_level:
            exp_subscore = min(85.0, 45.0 + (project_score * 0.45))
        else:
            exp_subscore = 20.0

    # 3. Certifications, Education & Achievements (0-100)
    cert_text = " ".join(certifications + resume_parsed.get("achievements", []))
    cert_skills = {s["name"] for s in extract_skills_from_text(cert_text)}
    has_education = bool(resume_parsed.get("educational_qualifications"))
    if certifications or resume_parsed.get("achievements"):
        cert_overlap = len(cert_skills & target_skills) if target_skills else 1
        cert_score = min(100.0, 60.0 + cert_overlap * 20.0)
    elif is_entry_level and has_education:
        cert_score = 65.0
    else:
        cert_score = 30.0 if is_entry_level else 15.0

    if is_entry_level and not has_work_history:
        # Entry-level fresher without work history is evaluated fairly on projects & academic credentials
        combined = (0.65 * project_score) + (0.20 * exp_subscore) + (0.15 * cert_score)
    elif is_entry_level:
        combined = (0.50 * project_score) + (0.35 * exp_subscore) + (0.15 * cert_score)
    else:
        combined = (0.40 * project_score) + (0.48 * exp_subscore) + (0.12 * cert_score)

    return {
        "score": round(max(0.0, min(100.0, combined)), 1),
        "project_score": round(project_score, 1),
        "experience_subscore": round(exp_subscore, 1),
        "certification_score": round(cert_score, 1),
        "is_entry_level_adjusted": is_entry_level,
    }


def analyze_resume_against_jd(
    resume_text: str,
    resume_parsed: Dict,
    jd_text: str,
    jd_parsed: Dict,
    thresholds: Dict[str, int] | None = None,
    embedding_model: str | None = None,
    use_transformer: bool = True,
) -> Dict:
    """Compute transparent, explainable match scores and detailed skill gap analysis."""
    req_skills: List[str] = list(dict.fromkeys(jd_parsed.get("required_technical_skills", [])))
    pref_skills: List[str] = [
        s
        for s in dict.fromkeys(jd_parsed.get("preferred_skills", []))
        if s not in req_skills
    ]
    soft_jd_skills: List[str] = list(dict.fromkeys(jd_parsed.get("soft_skills", [])))

    # Fallback if JD had almost no explicit technical keywords detected
    if not req_skills and pref_skills:
        req_skills = pref_skills
        pref_skills = []

    resume_all_skills = {
        s["name"]: s for s in resume_parsed.get("skills_detailed", [])
    }

    matched_skills: List[Dict] = []
    partial_skills: List[Dict] = []
    missing_skills: List[Dict] = []

    def _process_skill(skill_name: str, is_required: bool):
        category = get_skill_category(skill_name)
        if skill_name in resume_all_skills:
            valid_ctx, loc_str = _skill_has_substantive_context(
                skill_name, resume_parsed, resume_text
            )
            if valid_ctx:
                matched_skills.append(
                    {
                        "name": skill_name,
                        "category": category,
                        "requirement_type": "Required" if is_required else "Preferred",
                        "found_in": loc_str,
                        "why_matches": (
                            f"Directly satisfies the job's {'core' if is_required else 'preferred'} {category.lower()} requirement for {skill_name}."
                        ),
                    }
                )
                return 1.0
            else:
                partial_skills.append(
                    {
                        "name": skill_name,
                        "category": category,
                        "related_resume_skill": skill_name,
                        "explanation": f"{skill_name} was mentioned in the resume, but {loc_str.lower()} rather than practical experience.",
                    }
                )
                return 0.25

        # Check related / prerequisite skills for Partial Match
        for related_skill, explanation in RELATED_SKILL_MAP.get(skill_name, []):
            if related_skill in resume_all_skills:
                partial_skills.append(
                    {
                        "name": skill_name,
                        "category": category,
                        "related_resume_skill": related_skill,
                        "explanation": explanation,
                    }
                )
                return 0.40

        # Otherwise Missing Skill
        if is_required:
            importance = (
                "Critical"
                if category in {"Programming Languages", "Web & Backend Frameworks", "Data Science & AI", "Databases & ORMs"}
                else "High"
            )
        else:
            importance = "Medium" if category != "Soft Skills" else "Low"

        missing_skills.append(
            _build_missing_reason_and_advice(
                skill_name, category, importance, jd_parsed, resume_parsed
            )
        )
        return 0.0

    req_credits = [_process_skill(sk, True) for sk in req_skills]
    pref_credits = [_process_skill(sk, False) for sk in pref_skills]
    soft_credits = [_process_skill(sk, False) for sk in soft_jd_skills]

    req_pct = (sum(req_credits) / len(req_credits) * 100.0) if req_credits else 65.0
    secondary_credits = pref_credits + soft_credits
    if secondary_credits:
        pref_pct = sum(secondary_credits) / len(secondary_credits) * 100.0
        skill_score = (0.78 * req_pct) + (0.22 * pref_pct)
    else:
        skill_score = req_pct
    skill_score = round(max(0.0, min(100.0, skill_score)), 1)

    # Component 2: Semantic Similarity
    sem_result = compute_semantic_similarity(
        resume_text, jd_text, model_name=embedding_model, use_transformer=use_transformer
    )
    semantic_score = sem_result["score"]

    # Component 3: Project & Experience Relevance
    exp_result = _evaluate_project_and_experience_relevance(
        resume_parsed, jd_parsed, set(req_skills), set(pref_skills)
    )
    experience_score = exp_result["score"]

    # Weighted Formula: 0.50 * Skill + 0.30 * Semantic + 0.20 * Project & Experience
    overall_score = round(
        max(
            0.0,
            min(
                100.0,
                (0.50 * skill_score)
                + (0.30 * semantic_score)
                + (0.20 * experience_score),
            ),
        ),
        1,
    )
    match_category = classify_match_score(overall_score, thresholds)

    # Identify Resume Strengths from actual content
    strengths: List[Dict[str, str]] = []
    if matched_skills:
        top_matched = ", ".join(s["name"] for s in matched_skills[:5])
        strengths.append(
            {
                "area": "Relevant Technical Skills",
                "detail": f"Demonstrates {len(matched_skills)} matching job skills including {top_matched}.",
            }
        )
    if resume_parsed.get("projects"):
        strengths.append(
            {
                "area": "Hands-On Projects",
                "detail": f"Includes {len(resume_parsed['projects'])} project(s) showcasing practical application of skills.",
            }
        )
    if resume_parsed.get("internships"):
        strengths.append(
            {
                "area": "Internship Experience",
                "detail": "Includes internship experience relevant to early-career readiness.",
            }
        )
    if resume_parsed.get("work_experience"):
        strengths.append(
            {
                "area": "Work Experience",
                "detail": "Demonstrates real-world professional work history.",
            }
        )
    if resume_parsed.get("certifications"):
        strengths.append(
            {
                "area": "Certifications",
                "detail": f"Lists {len(resume_parsed['certifications'])} certification(s)/course credentials.",
            }
        )
    if resume_parsed.get("ats_signals", {}).get("has_quantified_metrics"):
        strengths.append(
            {
                "area": "Quantifiable Impact",
                "detail": "Uses measurable numbers or percentages to demonstrate project/work outcomes.",
            }
        )

    methodology = {
        "formula": "Overall Score = (0.50 × Skill Coverage) + (0.30 × Semantic Similarity) + (0.20 × Project & Experience Relevance)",
        "weights": {
            "skill_coverage": 0.50,
            "semantic_similarity": 0.30,
            "project_experience_relevance": 0.20,
        },
        "semantic_method": sem_result["method"],
        "semantic_model": sem_result.get("model"),
        "entry_level_adjusted": exp_result["is_entry_level_adjusted"],
        "required_skills_count": len(req_skills),
        "preferred_skills_count": len(pref_skills) + len(soft_jd_skills),
        "experience_breakdown": exp_result,
        "note": "Scores reflect transparent NLP and skill-evidence alignment rather than hiring probability.",
    }

    return {
        "overall_score": overall_score,
        "skill_score": skill_score,
        "semantic_score": semantic_score,
        "experience_score": experience_score,
        "match_category": match_category,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "partial_skills": partial_skills,
        "strengths": strengths,
        "methodology": methodology,
        "ai_summary": None,
        "ai_status": "pending",
        "ai_error": None,
    }
