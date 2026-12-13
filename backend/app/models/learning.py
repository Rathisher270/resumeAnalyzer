import json
from datetime import datetime, timezone
from app.models import db


class LearningRoadmap(db.Model):
    __tablename__ = "learning_roadmaps"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    analysis_id = db.Column(
        db.Integer, db.ForeignKey("analysis_reports.id"), nullable=False
    )
    roadmap_json = db.Column(db.Text, nullable=False, default="{}")
    progress = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    items = db.relationship(
        "LearningProgress",
        backref="roadmap",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="LearningProgress.id",
    )

    def get_roadmap(self) -> dict:
        try:
            return json.loads(self.roadmap_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_roadmap(self, data: dict) -> None:
        self.roadmap_json = json.dumps(data)

    def recalculate_progress(self) -> float:
        if not self.items:
            self.progress = 0.0
            return 0.0
        completed = sum(1 for item in self.items if item.completion_status)
        self.progress = round((completed / len(self.items)) * 100.0, 1)
        return self.progress

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "analysis_id": self.analysis_id,
            "job_title": (
                self.analysis.job_description.job_title or "Target Role"
                if self.analysis and self.analysis.job_description
                else "Target Role"
            ),
            "company_name": (
                self.analysis.job_description.company_name or ""
                if self.analysis and self.analysis.job_description
                else ""
            ),
            "roadmap": self.get_roadmap(),
            "progress": round(self.progress, 1),
            "progress_items": [item.to_dict() for item in self.items],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class LearningProgress(db.Model):
    __tablename__ = "learning_progress"

    id = db.Column(db.Integer, primary_key=True)
    roadmap_id = db.Column(
        db.Integer, db.ForeignKey("learning_roadmaps.id"), nullable=False, index=True
    )
    topic = db.Column(db.String(255), nullable=False)
    skill_name = db.Column(db.String(120), nullable=True)
    week_label = db.Column(db.String(60), nullable=True)
    completion_status = db.Column(db.Boolean, nullable=False, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "roadmap_id": self.roadmap_id,
            "topic": self.topic,
            "skill_name": self.skill_name,
            "week_label": self.week_label,
            "completion_status": self.completion_status,
            "completed_at": (
                self.completed_at.isoformat() if self.completed_at else None
            ),
        }
