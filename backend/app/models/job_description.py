import json
from datetime import datetime, timezone
from app.models import db


class JobDescription(db.Model):
    __tablename__ = "job_descriptions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    job_title = db.Column(db.String(200), nullable=True)
    company_name = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=False)
    parsed_json = db.Column(db.Text, nullable=False, default="{}")
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    analyses = db.relationship(
        "AnalysisReport",
        backref="job_description",
        lazy=True,
        cascade="all, delete-orphan",
    )

    def get_parsed(self) -> dict:
        try:
            return json.loads(self.parsed_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_parsed(self, data: dict) -> None:
        self.parsed_json = json.dumps(data)

    def to_dict(self, include_description: bool = True) -> dict:
        payload = {
            "id": self.id,
            "user_id": self.user_id,
            "job_title": self.job_title or "Target Role",
            "company_name": self.company_name or "",
            "parsed_data": self.get_parsed(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_description:
            payload["description"] = self.description
        return payload
