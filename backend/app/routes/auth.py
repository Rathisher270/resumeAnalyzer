from flask import Blueprint, g, jsonify, request, session
from sqlalchemy.exc import IntegrityError
from app.models import db
from app.models.user import User
from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.models.analysis import AnalysisReport, ResumeComparison
from app.models.learning import LearningRoadmap
from app.utils.auth import (
    generate_token,
    sanitize_text,
    token_required,
    validate_email,
    validate_password,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    full_name = sanitize_text(data.get("full_name", ""), 120)
    email = sanitize_text(data.get("email", ""), 255).lower()
    password = data.get("password", "")
    confirm_password = data.get("confirm_password", "")
    target_role = sanitize_text(data.get("target_role", ""), 120)
    experience_level = sanitize_text(data.get("experience_level", "fresher"), 50).lower()
    if experience_level not in {"fresher", "junior", "mid", "senior"}:
        experience_level = "fresher"

    if len(full_name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if not validate_email(email):
        return jsonify({"error": "Please enter a valid email address."}), 400

    valid_pw, pw_msg = validate_password(password)
    if not valid_pw:
        return jsonify({"error": pw_msg}), 400

    if password != confirm_password:
        return jsonify({"error": "Password and confirm password do not match."}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return (
            jsonify({"error": "An account with this email address already exists."}),
            409,
        )

    user = User(
        full_name=full_name,
        email=email,
        target_role=target_role or None,
        experience_level=experience_level,
    )
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify({"error": "An account with this email address already exists."}),
            409,
        )
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to register account right now."}), 500

    token = generate_token(user)
    session["user_id"] = user.id
    return (
        jsonify(
            {
                "message": "Account created successfully.",
                "token": token,
                "user": user.to_dict(),
            }
        ),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = sanitize_text(data.get("email", ""), 255).lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email address or password."}), 401

    token = generate_token(user)
    session["user_id"] = user.id
    return (
        jsonify(
            {
                "message": "Logged in successfully.",
                "token": token,
                "user": user.to_dict(),
            }
        ),
        200,
    )


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.route("/profile", methods=["GET"])
@token_required
def get_profile():
    user = g.current_user
    resumes_count = Resume.query.filter_by(user_id=user.id).count()
    jds_count = JobDescription.query.filter_by(user_id=user.id).count()
    reports = (
        AnalysisReport.query.filter_by(user_id=user.id)
        .order_by(AnalysisReport.created_at.desc())
        .all()
    )
    comparisons = (
        ResumeComparison.query.filter_by(user_id=user.id)
        .order_by(ResumeComparison.created_at.desc())
        .all()
    )
    roadmaps = (
        LearningRoadmap.query.filter_by(user_id=user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )

    latest_report = reports[0] if reports else None
    skills_identified = 0
    skills_to_improve = 0
    if latest_report:
        analysis_data = latest_report.get_analysis()
        skills_identified = len(analysis_data.get("matched_skills", []))
        skills_to_improve = len(analysis_data.get("missing_skills", [])) + len(
            analysis_data.get("partial_skills", [])
        )

    return (
        jsonify(
            {
                "user": user.to_dict(),
                "stats": {
                    "total_resumes": resumes_count,
                    "jobs_compared": jds_count,
                    "total_analyses": len(reports),
                    "latest_match_score": (
                        round(latest_report.overall_score, 1) if latest_report else None
                    ),
                    "skills_identified": skills_identified,
                    "skills_to_improve": skills_to_improve,
                },
                "recent_analyses": [r.to_dict(include_details=False) for r in reports[:5]],
                "recent_comparisons": [c.to_dict() for c in comparisons[:4]],
                "learning_roadmaps": [
                    {
                        "id": rm.id,
                        "analysis_id": rm.analysis_id,
                        "job_title": (
                            rm.analysis.job_description.job_title or "Target Role"
                            if rm.analysis and rm.analysis.job_description
                            else "Target Role"
                        ),
                        "progress": round(rm.progress, 1),
                        "total_topics": len(rm.items),
                        "completed_topics": sum(
                            1 for i in rm.items if i.completion_status
                        ),
                        "created_at": rm.created_at.isoformat() if rm.created_at else None,
                    }
                    for rm in roadmaps[:4]
                ],
            }
        ),
        200,
    )


@auth_bp.route("/profile", methods=["PATCH"])
@token_required
def update_profile():
    user = g.current_user
    data = request.get_json(silent=True) or {}

    if "full_name" in data:
        full_name = sanitize_text(data["full_name"], 120)
        if len(full_name) < 2:
            return jsonify({"error": "Full name must be at least 2 characters."}), 400
        user.full_name = full_name

    if "target_role" in data:
        user.target_role = sanitize_text(data["target_role"], 120) or None

    if "experience_level" in data:
        lvl = sanitize_text(data["experience_level"], 50).lower()
        if lvl in {"fresher", "junior", "mid", "senior"}:
            user.experience_level = lvl

    if "new_password" in data and data["new_password"]:
        current_pw = data.get("current_password", "")
        if not user.check_password(current_pw):
            return jsonify({"error": "Current password is incorrect."}), 400
        valid_pw, pw_msg = validate_password(data["new_password"])
        if not valid_pw:
            return jsonify({"error": pw_msg}), 400
        user.set_password(data["new_password"])

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update profile."}), 500

    return jsonify({"message": "Profile updated successfully.", "user": user.to_dict()}), 200
