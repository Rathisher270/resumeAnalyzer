import json
from datetime import datetime, timezone
from app.models import db


class AnalysisReport(db.Model):
    __tablename__ = "analysis_reports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=False)
    job_description_id = db.Column(
        db.Integer, db.ForeignKey("job_descriptions.id"), nullable=False
    )
    overall_score = db.Column(db.Float, nullable=False)
    skill_score = db.Column(db.Float, nullable=False)
    semantic_score = db.Column(db.Float, nullable=False)
    experience_score = db.Column(db.Float, nullable=False)
    match_category = db.Column(db.String(60), nullable=False)
    analysis_json = db.Column(db.Text, nullable=False, default="{}")
    recommendations_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    roadmaps = db.relationship(
        "LearningRoadmap", backref="analysis", lazy=True, cascade="all, delete-orphan"
    )

    def get_analysis(self) -> dict:
        try:
            return json.loads(self.analysis_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_analysis(self, data: dict) -> None:
        self.analysis_json = json.dumps(data)

    def get_recommendations(self) -> dict | None:
        if not self.recommendations_json:
            return None
        try:
            return json.loads(self.recommendations_json)
        except json.JSONDecodeError:
            return None

    def set_recommendations(self, data: dict) -> None:
        self.recommendations_json = json.dumps(data)

    def to_dict(self, include_details: bool = True) -> dict:
        payload = {
            "id": self.id,
            "user_id": self.user_id,
            "resume_id": self.resume_id,
            "job_description_id": self.job_description_id,
            "resume_filename": self.resume.filename if self.resume else None,
            "resume_version": self.resume.version_number if self.resume else None,
            "job_title": (
                self.job_description.job_title or "Target Role"
                if self.job_description
                else "Target Role"
            ),
            "company_name": (
                self.job_description.company_name or ""
                if self.job_description
                else ""
            ),
            "overall_score": round(self.overall_score, 1),
            "skill_score": round(self.skill_score, 1),
            "semantic_score": round(self.semantic_score, 1),
            "experience_score": round(self.experience_score, 1),
            "match_category": self.match_category,
            "has_recommendations": bool(self.recommendations_json),
            "has_roadmap": len(self.roadmaps) > 0,
            "roadmap_id": self.roadmaps[-1].id if self.roadmaps else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_details:
            payload["analysis"] = self.get_analysis()
            payload["recommendations"] = self.get_recommendations()
            if self.resume:
                payload["resume"] = self.resume.to_dict(include_text=False)
            if self.job_description:
                payload["job_description"] = self.job_description.to_dict(
                    include_description=True
                )
        return payload


class ResumeComparison(db.Model):
    __tablename__ = "resume_comparisons"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    original_analysis_id = db.Column(
        db.Integer, db.ForeignKey("analysis_reports.id"), nullable=False
    )
    updated_analysis_id = db.Column(
        db.Integer, db.ForeignKey("analysis_reports.id"), nullable=False
    )
    score_difference = db.Column(db.Float, nullable=False)
    comparison_json = db.Column(db.Text, nullable=False, default="{}")
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    original_analysis = db.relationship(
        "AnalysisReport", foreign_keys=[original_analysis_id]
    )
    updated_analysis = db.relationship(
        "AnalysisReport", foreign_keys=[updated_analysis_id]
    )

    def get_comparison(self) -> dict:
        try:
            return json.loads(self.comparison_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_comparison(self, data: dict) -> None:
        self.comparison_json = json.dumps(data)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "original_analysis_id": self.original_analysis_id,
            "updated_analysis_id": self.updated_analysis_id,
            "score_difference": round(self.score_difference, 1),
            "comparison": self.get_comparison(),
            "original_summary": (
                self.original_analysis.to_dict(include_details=False)
                if self.original_analysis
                else None
            ),
            "updated_summary": (
                self.updated_analysis.to_dict(include_details=False)
                if self.updated_analysis
                else None
            ),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
