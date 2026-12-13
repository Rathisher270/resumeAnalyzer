from flask import Blueprint, g, jsonify, send_file
from app.models.analysis import AnalysisReport
from app.models.learning import LearningRoadmap
from app.services.pdf_report import build_analysis_pdf
from app.utils.auth import token_required

report_bp = Blueprint("report", __name__, url_prefix="/api/report")


@report_bp.route("/<int:analysis_id>/pdf", methods=["GET"])
@token_required
def download_pdf_report(analysis_id: int):
    report = AnalysisReport.query.filter_by(
        id=analysis_id, user_id=g.current_user.id
    ).first()
    if not report:
        return jsonify({"error": "Analysis report not found."}), 404

    roadmap = LearningRoadmap.query.filter_by(
        analysis_id=report.id, user_id=g.current_user.id
    ).first()

    pdf_buffer = build_analysis_pdf(
        report_dict=report.to_dict(include_details=True),
        roadmap_dict=roadmap.to_dict() if roadmap else None,
    )
    filename = f"ResumeIQ_Report_{report.id}.pdf"
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
