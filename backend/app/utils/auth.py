import re
from datetime import datetime, timedelta, timezone
from functools import wraps
import jwt
from flask import current_app, g, jsonify, request
from app.models import db
from app.models.user import User

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_email(email: str) -> bool:
    return bool(email and EMAIL_REGEX.match(email.strip()))


def validate_password(password: str) -> tuple[bool, str]:
    if not password or len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not any(ch.isalpha() for ch in password) or not any(
        ch.isdigit() for ch in password
    ):
        return (
            False,
            "Password must contain at least one letter and one number.",
        )
    return True, ""


def sanitize_text(value: str, max_length: int = 200) -> str:
    if not isinstance(value, str):
        return ""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", value).strip()
    return cleaned[:max_length]


def generate_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    exp = now + timedelta(hours=current_app.config["JWT_EXPIRATION_HOURS"])
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "iat": now,
        "exp": exp,
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )


def decode_token(token: str) -> dict:
    return jwt.decode(
        token,
        current_app.config["JWT_SECRET_KEY"],
        algorithms=[current_app.config["JWT_ALGORITHM"]],
    )


def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return (
                jsonify({"error": "Authentication required. Please log in."}),
                401,
            )
        token = auth_header.split(" ", 1)[1].strip()
        if not token:
            return (
                jsonify({"error": "Authentication token is missing."}),
                401,
            )
        try:
            payload = decode_token(token)
            user_id = int(payload.get("sub", 0))
            user = db.session.get(User, user_id)
            if not user:
                return jsonify({"error": "User account no longer exists."}), 401
            g.current_user = user
        except jwt.ExpiredSignatureError:
            return (
                jsonify({"error": "Your session has expired. Please log in again."}),
                401,
            )
        except (jwt.InvalidTokenError, ValueError):
            return jsonify({"error": "Invalid authentication token."}), 401
        return fn(*args, **kwargs)

    return wrapper
