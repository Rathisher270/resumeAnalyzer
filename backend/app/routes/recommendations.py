from flask import Blueprint, g, jsonify, request
from app.ai.gemini_service import GeminiServiceError, generate_resume_improvements
from app.models import db
from app.models.analysis import AnalysisReport
from app.utils.auth import token_required

recommendations_bp = Blueprint(
    "recommendations", __name__, url_prefix="/api/recommendations"
)


@recommendations_bp.route("/generate", methods=["POST"])
@token_required
def generate_recommendations():
    data = request.get_json(silent=True) or {}
    analysis_id = data.get("analysis_id")
    force_refresh = bool(data.get("force_refresh", False))

    if not analysis_id:
        return jsonify({"error": "analysis_id is required."}), 400

    report = AnalysisReport.query.filter_by(
        id=analysis_id, user_id=g.current_user.id
    ).first()
    if not report:
        return jsonify({"error": "Analysis report not found."}), 404

    existing = report.get_recommendations()
    if existing and not force_refresh:
        return jsonify({"recommendations": existing, "cached": True}), 200

    try:
        recs = generate_resume_improvements(
            resume_text=report.resume.extracted_text,
            resume_parsed=report.resume.get_parsed(),
            jd_text=report.job_description.description,
            jd_parsed=report.job_description.get_parsed(),
            scoring_result=report.get_analysis(),
        )
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code

    report.set_recommendations(recs)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to save recommendations."}), 500

    return jsonify({"recommendations": recs, "cached": False}), 200


@recommendations_bp.route("/<int:analysis_id>", methods=["GET"])
@token_required
def get_recommendations(analysis_id: int):
    report = AnalysisReport.query.filter_by(
        id=analysis_id, user_id=g.current_user.id
    ).first()
    if not report:
        return jsonify({"error": "Analysis report not found."}), 404

    recs = report.get_recommendations()
    if not recs:
        return (
            jsonify(
                {
                    "recommendations": None,
                    "message": "Improvement suggestions have not been generated for this report yet.",
                }
            ),
            200,
        )
    return jsonify({"recommendations": recs}), 200
