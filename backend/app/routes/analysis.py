from flask import Blueprint, current_app, g, jsonify, request
from app.ai.gemini_service import (
    GeminiServiceError,
    generate_analysis_narrative,
    generate_comparison_explanation,
)
from app.ai.scoring_engine import analyze_resume_against_jd
from app.models import db
from app.models.analysis import AnalysisReport, ResumeComparison
from app.models.job_description import JobDescription
from app.models.resume import Resume
from app.services.jd_parser import parse_job_description
from app.utils.auth import token_required
from app.utils.validators import validate_job_description_input

analysis_bp = Blueprint("analysis", __name__, url_prefix="/api")


def _run_full_analysis(resume: Resume, jd: JobDescription) -> dict:
    resume_parsed = resume.get_parsed()
    jd_parsed = jd.get_parsed()
    use_transformer = not current_app.config.get("TESTING", False)

    result = analyze_resume_against_jd(
        resume_text=resume.extracted_text,
        resume_parsed=resume_parsed,
        jd_text=jd.description,
        jd_parsed=jd_parsed,
        thresholds=current_app.config.get("MATCH_THRESHOLDS"),
        embedding_model=current_app.config.get("EMBEDDING_MODEL"),
        use_transformer=use_transformer,
    )

    try:
        narrative = generate_analysis_narrative(
            resume_text=resume.extracted_text,
            resume_parsed=resume_parsed,
            jd_parsed=jd_parsed,
            scoring_result=result,
        )
        result["ai_summary"] = narrative
        result["ai_status"] = "connected"
        result["ai_error"] = None
    except GeminiServiceError as exc:
        # Honest error reporting: never return fabricated Gemini text when Gemini fails
        result["ai_summary"] = None
        result["ai_status"] = "unavailable"
        result["ai_error"] = exc.message

    return result


@analysis_bp.route("/analyze", methods=["POST"])
@token_required
def analyze():
    data = request.get_json(silent=True) or {}
    resume_id = data.get("resume_id")
    jd_id = data.get("job_description_id")

    if not resume_id:
        return jsonify({"error": "Please upload or select a resume first."}), 400

    resume = Resume.query.filter_by(id=resume_id, user_id=g.current_user.id).first()
    if not resume:
        return jsonify({"error": "Selected resume was not found."}), 404

    if jd_id:
        jd = JobDescription.query.filter_by(id=jd_id, user_id=g.current_user.id).first()
        if not jd:
            return jsonify({"error": "Selected job description was not found."}), 404
    else:
        is_valid, err_msg, cleaned = validate_job_description_input(
            data.get("description", ""),
            data.get("job_title", ""),
            data.get("company_name", ""),
        )
        if not is_valid:
            return jsonify({"error": err_msg}), 400
        parsed_jd = parse_job_description(
            cleaned["description"],
            cleaned["job_title"],
            cleaned["company_name"],
        )
        jd = JobDescription(
            user_id=g.current_user.id,
            job_title=cleaned["job_title"] or None,
            company_name=cleaned["company_name"] or None,
            description=cleaned["description"],
        )
        jd.set_parsed(parsed_jd)
        db.session.add(jd)
        db.session.flush()

    result = _run_full_analysis(resume, jd)

    report = AnalysisReport(
        user_id=g.current_user.id,
        resume_id=resume.id,
        job_description_id=jd.id,
        overall_score=result["overall_score"],
        skill_score=result["skill_score"],
        semantic_score=result["semantic_score"],
        experience_score=result["experience_score"],
        match_category=result["match_category"],
    )
    report.set_analysis(result)

    try:
        db.session.add(report)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to save analysis report."}), 500

    return (
        jsonify(
            {
                "message": "Resume analysis completed.",
                "report": report.to_dict(include_details=True),
            }
        ),
        201,
    )


@analysis_bp.route("/analysis/history", methods=["GET"])
@token_required
def analysis_history():
    reports = (
        AnalysisReport.query.filter_by(user_id=g.current_user.id)
        .order_by(AnalysisReport.created_at.desc())
        .all()
    )
    return (
        jsonify({"reports": [r.to_dict(include_details=False) for r in reports]}),
        200,
    )


@analysis_bp.route("/analysis/<int:report_id>", methods=["GET"])
@token_required
def get_analysis(report_id: int):
    report = AnalysisReport.query.filter_by(
        id=report_id, user_id=g.current_user.id
    ).first()
    if not report:
        return jsonify({"error": "Analysis report not found."}), 404
    return jsonify({"report": report.to_dict(include_details=True)}), 200


@analysis_bp.route("/analysis/compare", methods=["POST"])
@token_required
def compare_resumes():
    data = request.get_json(silent=True) or {}
    original_analysis_id = data.get("original_analysis_id")
    updated_resume_id = data.get("updated_resume_id")

    if not original_analysis_id or not updated_resume_id:
        return (
            jsonify(
                {
                    "error": "Both original_analysis_id and updated_resume_id are required."
                }
            ),
            400,
        )

    orig_report = AnalysisReport.query.filter_by(
        id=original_analysis_id, user_id=g.current_user.id
    ).first()
    if not orig_report:
        return jsonify({"error": "Original analysis report not found."}), 404

    updated_resume = Resume.query.filter_by(
        id=updated_resume_id, user_id=g.current_user.id
    ).first()
    if not updated_resume:
        return jsonify({"error": "Updated resume not found."}), 404

    if updated_resume.id == orig_report.resume_id:
        return (
            jsonify(
                {
                    "error": "Please select or upload an updated version of your resume to compare against the original."
                }
            ),
            400,
        )

    # Analyze updated resume against the EXACT SAME job description
    jd = orig_report.job_description
    new_result = _run_full_analysis(updated_resume, jd)

    new_report = AnalysisReport(
        user_id=g.current_user.id,
        resume_id=updated_resume.id,
        job_description_id=jd.id,
        overall_score=new_result["overall_score"],
        skill_score=new_result["skill_score"],
        semantic_score=new_result["semantic_score"],
        experience_score=new_result["experience_score"],
        match_category=new_result["match_category"],
    )
    new_report.set_analysis(new_result)
    db.session.add(new_report)
    db.session.flush()

    orig_analysis = orig_report.get_analysis()
    orig_matched = {s["name"] for s in orig_analysis.get("matched_skills", [])}
    new_matched = {s["name"] for s in new_result.get("matched_skills", [])}
    orig_missing = {s["name"] for s in orig_analysis.get("missing_skills", [])}
    new_missing_list = new_result.get("missing_skills", [])

    newly_matched_skills = sorted(list(new_matched - orig_matched))
    still_missing_skills = [s["name"] for s in new_missing_list]
    resolved_from_missing = sorted(list(orig_missing & new_matched))

    orig_sections = set(orig_report.resume.get_parsed().get("sections_detected", []))
    new_sections = set(updated_resume.get_parsed().get("sections_detected", []))
    improved_sections = sorted(
        [sec.replace("_", " ").title() for sec in (new_sections - orig_sections)]
    )

    if new_result["semantic_score"] > orig_report.semantic_score + 2:
        improved_sections.append("Role Terminology & Context Alignment")
    if new_result["experience_score"] > orig_report.experience_score + 2:
        improved_sections.append("Projects & Experience Relevance")

    score_diff = round(new_report.overall_score - orig_report.overall_score, 1)

    remaining_recommendations = [
        f"Acquire or demonstrate {s['name']} ({s['importance']} priority)"
        for s in new_missing_list[:6]
    ]
    for p in new_result.get("partial_skills", [])[:3]:
        remaining_recommendations.append(
            f"Deepen practical evidence of {p['name']} beyond basic {p['related_resume_skill']}"
        )

    gemini_explanation = None
    gemini_error = None
    try:
        gemini_explanation = generate_comparison_explanation(
            original_report=orig_report.to_dict(include_details=False),
            updated_report=new_report.to_dict(include_details=False),
            newly_matched=newly_matched_skills,
            remaining_missing=still_missing_skills,
        )
    except GeminiServiceError as exc:
        gemini_error = exc.message

    comp_payload = {
        "original_overall_score": round(orig_report.overall_score, 1),
        "updated_overall_score": round(new_report.overall_score, 1),
        "score_difference": score_diff,
        "component_deltas": {
            "skill_score": round(new_report.skill_score - orig_report.skill_score, 1),
            "semantic_score": round(
                new_report.semantic_score - orig_report.semantic_score, 1
            ),
            "experience_score": round(
                new_report.experience_score - orig_report.experience_score, 1
            ),
        },
        "newly_matched_skills": newly_matched_skills,
        "resolved_missing_skills": resolved_from_missing,
        "remaining_missing_skills": still_missing_skills,
        "improved_sections": list(dict.fromkeys(improved_sections)),
        "remaining_recommendations": remaining_recommendations,
        "ai_explanation": gemini_explanation,
        "ai_error": gemini_error,
    }

    comparison = ResumeComparison(
        user_id=g.current_user.id,
        original_analysis_id=orig_report.id,
        updated_analysis_id=new_report.id,
        score_difference=score_diff,
    )
    comparison.set_comparison(comp_payload)

    try:
        db.session.add(comparison)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to save comparison results."}), 500

    return (
        jsonify(
            {
                "message": "Resume comparison completed.",
                "comparison": comparison.to_dict(),
                "updated_report": new_report.to_dict(include_details=True),
            }
        ),
        201,
    )


@analysis_bp.route("/analysis/comparisons", methods=["GET"])
@token_required
def list_comparisons():
    comps = (
        ResumeComparison.query.filter_by(user_id=g.current_user.id)
        .order_by(ResumeComparison.created_at.desc())
        .all()
    )
    return jsonify({"comparisons": [c.to_dict() for c in comps]}), 200


@analysis_bp.route("/analysis/compare/<int:comparison_id>", methods=["GET"])
@token_required
def get_comparison(comparison_id: int):
    comp = ResumeComparison.query.filter_by(
        id=comparison_id, user_id=g.current_user.id
    ).first()
    if not comp:
        return jsonify({"error": "Comparison not found."}), 404
    return jsonify({"comparison": comp.to_dict()}), 200
