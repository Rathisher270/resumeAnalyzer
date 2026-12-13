from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request
from app.ai.gemini_service import GeminiServiceError, generate_learning_roadmap_ai
from app.models import db
from app.models.analysis import AnalysisReport
from app.models.learning import LearningProgress, LearningRoadmap
from app.utils.auth import token_required

learning_bp = Blueprint("learning", __name__, url_prefix="/api/learning")


@learning_bp.route("/generate", methods=["POST"])
@token_required
def generate_roadmap():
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

    existing = LearningRoadmap.query.filter_by(
        analysis_id=report.id, user_id=g.current_user.id
    ).first()
    if existing and not force_refresh:
        return jsonify({"roadmap": existing.to_dict(), "cached": True}), 200

    try:
        roadmap_data = generate_learning_roadmap_ai(
            jd_parsed=report.job_description.get_parsed(),
            resume_parsed=report.resume.get_parsed(),
            scoring_result=report.get_analysis(),
            experience_level=g.current_user.experience_level or "fresher",
        )
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code

    if existing and force_refresh:
        db.session.delete(existing)
        db.session.flush()

    roadmap = LearningRoadmap(
        user_id=g.current_user.id,
        analysis_id=report.id,
        progress=0.0,
    )
    roadmap.set_roadmap(roadmap_data)
    db.session.add(roadmap)
    db.session.flush()

    for week in roadmap_data.get("weeks", []):
        week_label = week.get("week_label") or f"Week {week.get('week_number', 1)}"
        focus_skill = week.get("focus_skill", "")
        for topic in week.get("topics", []):
            item = LearningProgress(
                roadmap_id=roadmap.id,
                topic=str(topic)[:255],
                skill_name=str(focus_skill)[:120],
                week_label=str(week_label)[:60],
                completion_status=False,
            )
            db.session.add(item)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to save learning roadmap."}), 500

    return jsonify({"roadmap": roadmap.to_dict(), "cached": False}), 201


@learning_bp.route("/history", methods=["GET"])
@token_required
def list_roadmaps():
    roadmaps = (
        LearningRoadmap.query.filter_by(user_id=g.current_user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
    return jsonify({"roadmaps": [rm.to_dict() for rm in roadmaps]}), 200


@learning_bp.route("/by-analysis/<int:analysis_id>", methods=["GET"])
@token_required
def get_roadmap_by_analysis(analysis_id: int):
    roadmap = LearningRoadmap.query.filter_by(
        analysis_id=analysis_id, user_id=g.current_user.id
    ).first()
    if not roadmap:
        return jsonify({"roadmap": None}), 200
    return jsonify({"roadmap": roadmap.to_dict()}), 200


@learning_bp.route("/<int:roadmap_id>", methods=["GET"])
@token_required
def get_roadmap(roadmap_id: int):
    roadmap = LearningRoadmap.query.filter_by(
        id=roadmap_id, user_id=g.current_user.id
    ).first()
    if not roadmap:
        return jsonify({"error": "Learning roadmap not found."}), 404
    return jsonify({"roadmap": roadmap.to_dict()}), 200


@learning_bp.route("/progress", methods=["PATCH"])
@token_required
def update_progress():
    data = request.get_json(silent=True) or {}
    item_id = data.get("item_id")
    completion_status = data.get("completion_status")

    if item_id is None or completion_status is None:
        return (
            jsonify({"error": "item_id and completion_status are required."}),
            400,
        )

    item = db.session.get(LearningProgress, item_id)
    if not item:
        return jsonify({"error": "Learning topic not found."}), 404

    roadmap = LearningRoadmap.query.filter_by(
        id=item.roadmap_id, user_id=g.current_user.id
    ).first()
    if not roadmap:
        return jsonify({"error": "Unauthorized access to learning roadmap."}), 403

    item.completion_status = bool(completion_status)
    item.completed_at = datetime.now(timezone.utc) if item.completion_status else None
    new_progress = roadmap.recalculate_progress()

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update learning progress."}), 500

    return (
        jsonify(
            {
                "message": "Progress updated.",
                "item": item.to_dict(),
                "progress": new_progress,
            }
        ),
        200,
    )
