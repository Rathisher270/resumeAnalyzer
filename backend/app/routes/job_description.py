from flask import Blueprint, g, jsonify, request
from app.models import db
from app.models.job_description import JobDescription
from app.services.jd_parser import parse_job_description
from app.utils.auth import token_required
from app.utils.validators import validate_job_description_input

jd_bp = Blueprint("job_description", __name__, url_prefix="/api/job-description")


@jd_bp.route("", methods=["POST"])
@token_required
def create_job_description():
    data = request.get_json(silent=True) or {}
    is_valid, err_msg, cleaned = validate_job_description_input(
        data.get("description", ""),
        data.get("job_title", ""),
        data.get("company_name", ""),
    )
    if not is_valid:
        return jsonify({"error": err_msg}), 400

    parsed = parse_job_description(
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
    jd.set_parsed(parsed)

    try:
        db.session.add(jd)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to save job description."}), 500

    return (
        jsonify(
            {
                "message": "Job description processed successfully.",
                "job_description": jd.to_dict(include_description=True),
            }
        ),
        201,
    )


@jd_bp.route("/history", methods=["GET"])
@token_required
def jd_history():
    jds = (
        JobDescription.query.filter_by(user_id=g.current_user.id)
        .order_by(JobDescription.created_at.desc())
        .all()
    )
    return (
        jsonify(
            {
                "job_descriptions": [
                    jd.to_dict(include_description=False) for jd in jds
                ]
            }
        ),
        200,
    )


@jd_bp.route("/<int:jd_id>", methods=["GET"])
@token_required
def get_job_description(jd_id: int):
    jd = JobDescription.query.filter_by(id=jd_id, user_id=g.current_user.id).first()
    if not jd:
        return jsonify({"error": "Job description not found."}), 404
    return jsonify({"job_description": jd.to_dict(include_description=True)}), 200
