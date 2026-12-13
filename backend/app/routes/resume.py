import logging
import os
from pathlib import Path
from flask import Blueprint, current_app, g, jsonify, request
from app.models import db
from app.models.resume import Resume
from app.services.resume_parser import extract_resume_text, parse_resume_structure
from app.utils.auth import token_required
from app.utils.validators import build_safe_upload_path, validate_resume_file

logger = logging.getLogger(__name__)
resume_bp = Blueprint("resume", __name__, url_prefix="/api/resume")


@resume_bp.route("/upload", methods=["POST"])
@token_required
def upload_resume():
    file = request.files.get("file")
    max_bytes = current_app.config["MAX_CONTENT_LENGTH"]
    is_valid, err_msg, ext = validate_resume_file(file, max_bytes)
    if not is_valid:
        return jsonify({"error": err_msg}), 400

    parent_resume_id = request.form.get("parent_resume_id", type=int)
    user = g.current_user

    safe_original, stored_name, dest_path = build_safe_upload_path(
        current_app.config["UPLOAD_FOLDER"], user.id, file.filename, ext
    )

    try:
        file.save(str(dest_path))
        file_size = dest_path.stat().st_size
        raw_text, extraction_meta = extract_resume_text(
            dest_path, ext, display_name=safe_original
        )
        parsed = parse_resume_structure(raw_text)
        logger.info(
            "Resume upload parsed | user_id=%s | file=%s | file_type=%s | pages=%s | extracted_len=%d | ocr_triggered=%s",
            user.id,
            safe_original,
            ext,
            extraction_meta.get("page_count", 1),
            len(raw_text),
            extraction_meta.get("ocr_triggered", False),
        )
    except ValueError as exc:
        logger.warning(
            "Resume upload rejected | user_id=%s | file=%s | reason=%s",
            user.id,
            safe_original,
            str(exc),
        )
        try:
            dest_path.unlink(missing_ok=True)
        except OSError:
            pass
        return jsonify({"error": str(exc)}), 422
    except Exception as exc:
        logger.exception(
            "Resume upload unexpected error | user_id=%s | file=%s | error_type=%s",
            user.id,
            safe_original,
            type(exc).__name__,
        )
        try:
            dest_path.unlink(missing_ok=True)
        except OSError:
            pass
        return (
            jsonify(
                {
                    "error": "An unexpected error occurred while reading the uploaded resume."
                }
            ),
            500,
        )

    # Determine version number cleanly
    version_number = 1
    if parent_resume_id:
        parent = Resume.query.filter_by(id=parent_resume_id, user_id=user.id).first()
        if parent:
            version_number = parent.version_number + 1
    else:
        latest = (
            Resume.query.filter_by(user_id=user.id)
            .order_by(Resume.version_number.desc())
            .first()
        )
        if latest:
            version_number = latest.version_number + 1

    resume = Resume(
        user_id=user.id,
        filename=safe_original,
        stored_filename=stored_name,
        file_size=file_size,
        file_type=ext,
        extracted_text=raw_text,
        version_number=version_number,
        parent_resume_id=parent_resume_id if parent_resume_id else None,
    )
    resume.set_parsed(parsed)

    try:
        db.session.add(resume)
        db.session.commit()
    except Exception:
        db.session.rollback()
        if dest_path.exists():
            dest_path.unlink(missing_ok=True)
        return jsonify({"error": "Failed to save resume data to database."}), 500

    return (
        jsonify(
            {
                "message": "Resume uploaded and parsed successfully.",
                "resume": resume.to_dict(include_text=False),
            }
        ),
        201,
    )


@resume_bp.route("/history", methods=["GET"])
@token_required
def resume_history():
    resumes = (
        Resume.query.filter_by(user_id=g.current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )
    return jsonify({"resumes": [r.to_dict(include_text=False) for r in resumes]}), 200


@resume_bp.route("/<int:resume_id>", methods=["GET"])
@token_required
def get_resume(resume_id: int):
    resume = Resume.query.filter_by(id=resume_id, user_id=g.current_user.id).first()
    if not resume:
        return jsonify({"error": "Resume not found."}), 404
    return jsonify({"resume": resume.to_dict(include_text=True)}), 200


@resume_bp.route("/<int:resume_id>", methods=["DELETE"])
@token_required
def delete_resume(resume_id: int):
    resume = Resume.query.filter_by(id=resume_id, user_id=g.current_user.id).first()
    if not resume:
        return jsonify({"error": "Resume not found."}), 404

    file_path = (
        Path(current_app.config["UPLOAD_FOLDER"])
        / f"user_{g.current_user.id}"
        / resume.stored_filename
    )
    try:
        db.session.delete(resume)
        db.session.commit()
        if file_path.exists():
            os.remove(file_path)
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to delete resume."}), 500

    return jsonify({"message": "Resume deleted successfully."}), 200
