from datetime import datetime, timezone
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    target_role = db.Column(db.String(120), nullable=True)
    experience_level = db.Column(db.String(50), nullable=False, default="fresher")
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    resumes = db.relationship(
        "Resume", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    job_descriptions = db.relationship(
        "JobDescription", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    analysis_reports = db.relationship(
        "AnalysisReport", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    learning_roadmaps = db.relationship(
        "LearningRoadmap", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "target_role": self.target_role,
            "experience_level": self.experience_level,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
