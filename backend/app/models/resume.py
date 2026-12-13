import json
from datetime import datetime, timezone
from app.models import db


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    file_type = db.Column(db.String(20), nullable=False)
    extracted_text = db.Column(db.Text, nullable=False)
    parsed_json = db.Column(db.Text, nullable=False, default="{}")
    uploaded_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    version_number = db.Column(db.Integer, nullable=False, default=1)
    parent_resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=True)

    analyses = db.relationship(
        "AnalysisReport", backref="resume", lazy=True, cascade="all, delete-orphan"
    )

    def get_parsed(self) -> dict:
        try:
            return json.loads(self.parsed_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_parsed(self, data: dict) -> None:
        self.parsed_json = json.dumps(data)

    def to_dict(self, include_text: bool = False) -> dict:
        payload = {
            "id": self.id,
            "user_id": self.user_id,
            "filename": self.filename,
            "file_size": self.file_size,
            "file_type": self.file_type,
            "parsed_data": self.get_parsed(),
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
            "version_number": self.version_number,
            "parent_resume_id": self.parent_resume_id,
        }
        if include_text:
            payload["extracted_text"] = self.extracted_text
        return payload
