import os
import re
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

PDF_MAGIC = b"%PDF"
DOCX_MAGIC = b"PK\x03\x04"  # ZIP container used by .docx


def validate_resume_file(file_storage, max_bytes: int) -> tuple[bool, str, str]:
    """Validate uploaded resume file extension, size, and magic header.

    Returns: (is_valid, error_message, file_ext)
    """
    if file_storage is None or not file_storage.filename:
        return False, "Please select a PDF or DOCX resume file to upload.", ""

    raw_name = file_storage.filename.strip()
    if "." not in raw_name:
        return False, "Invalid file format. Only PDF and DOCX files are supported.", ""

    ext = raw_name.rsplit(".", 1)[1].lower()
    if ext not in {"pdf", "docx"}:
        return (
            False,
            f"Unsupported file format '.{ext}'. Please upload a PDF or DOCX file.",
            "",
        )

    # Check actual stream size safely
    stream = file_storage.stream
    current_pos = stream.tell()
    stream.seek(0, os.SEEK_END)
    size = stream.tell()
    stream.seek(current_pos)

    if size == 0:
        return False, "The uploaded file is empty (0 bytes). Please upload a valid resume.", ""
    if size > max_bytes:
        max_mb = round(max_bytes / (1024 * 1024), 1)
        return (
            False,
            f"File exceeds the maximum allowed size of {max_mb} MB.",
            "",
        )

    header = stream.read(1024)
    stream.seek(current_pos)

    if ext == "pdf" and PDF_MAGIC not in header:
        return (
            False,
            "The file does not appear to be a valid PDF document.",
            "",
        )
    if ext == "docx" and not header.startswith(DOCX_MAGIC):
        return (
            False,
            "The file does not appear to be a valid DOCX document.",
            "",
        )

    return True, "", ext


def build_safe_upload_path(upload_root: str, user_id: int, original_filename: str, ext: str) -> tuple[str, str, Path]:
    safe_original = secure_filename(original_filename) or f"resume.{ext}"
    stored_name = f"{uuid.uuid4().hex}_{safe_original}"
    user_dir = Path(upload_root) / f"user_{user_id}"
    user_dir.mkdir(parents=True, exist_ok=True)
    return safe_original, stored_name, user_dir / stored_name


def validate_job_description_input(description: str, job_title: str = "", company_name: str = "") -> tuple[bool, str, dict]:
    if not isinstance(description, str) or not description.strip():
        return False, "Job description is required. Please paste the target job description.", {}

    cleaned_desc = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", description).strip()
    if len(cleaned_desc) < 50:
        return (
            False,
            "The job description is too short (minimum 50 characters). Please paste the full job description for accurate skill matching.",
            {},
        )
    if len(cleaned_desc) > 25000:
        return (
            False,
            "The job description exceeds the 25,000 character limit. Please trim unnecessary boilerplate.",
            {},
        )

    cleaned_title = re.sub(r"[\x00-\x1f\x7f]", "", (job_title or "")).strip()[:200]
    cleaned_company = re.sub(r"[\x00-\x1f\x7f]", "", (company_name or "")).strip()[:200]

    return (
        True,
        "",
        {
            "job_title": cleaned_title,
            "company_name": cleaned_company,
            "description": cleaned_desc,
        },
    )
