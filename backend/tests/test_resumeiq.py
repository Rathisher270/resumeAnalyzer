import io
import json
import logging
from pathlib import Path
import pymupdf
import pytest
from docx import Document
from PIL import Image, ImageDraw, ImageFont

from app import create_app
from app.ai.scoring_engine import analyze_resume_against_jd, classify_match_score
from app.ai.semantic_engine import compute_semantic_similarity
from app.models import db
from app.models.learning import LearningProgress, LearningRoadmap
from app.services.jd_parser import parse_job_description
from app.services.resume_parser import (
    _resolve_tesseract_cmd,
    extract_resume_text,
    parse_resume_structure,
)
from config import TestConfig


@pytest.fixture()
def app_ctx(tmp_path):
    class LocalTestConfig(TestConfig):
        UPLOAD_FOLDER = str(tmp_path / "uploads")
        GEMINI_API_KEY = ""

    app = create_app(LocalTestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app_ctx):
    return app_ctx.test_client()


def _make_pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    y = 50
    for line in text.splitlines():
        page.insert_text((50, y), line, fontsize=10)
        y += 14
        if y > 760:
            page = doc.new_page()
            y = 50
    data = doc.tobytes()
    doc.close()
    return data


def _make_docx_bytes(text: str) -> bytes:
    doc = Document()
    for line in text.splitlines():
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


def _register_and_login(client, email="student@example.com", name="Aarav Sharma"):
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": "Password123",
            "confirm_password": "Password123",
            "target_role": "Python Developer",
            "experience_level": "fresher",
        },
    )
    assert resp.status_code == 201
    return resp.get_json()["token"]


SAMPLE_JD = """
Junior Python Backend Developer
Required Qualifications:
- Strong proficiency in Python and Flask for building backend web applications.
- Experience designing and consuming REST APIs and integrating SQL or PostgreSQL databases.
- Familiarity with Git, GitHub, and unit testing using Pytest.
- Bachelor's degree in Computer Science or related field. Entry-level / fresher candidates with strong projects are encouraged to apply.

Preferred / Nice to Have:
- Experience with Docker, SQLAlchemy, and React.
- Strong problem solving and communication skills.
"""


def test_scoring_all_required_skills_vs_few_skills():
    jd_parsed = parse_job_description(SAMPLE_JD, "Junior Python Backend Developer", "TechCorp")

    strong_resume = """
    Priya Nair
    priya.nair@example.com | +91 9876543210
    Summary
    Computer Science graduate skilled in Python, Flask, REST API development, PostgreSQL, SQLAlchemy, Pytest, Git, and Docker.
    Skills
    Python, Flask, REST API, SQL, PostgreSQL, SQLAlchemy, Git, GitHub, Pytest, Docker, React, Problem Solving, Communication
    Projects
    Smart Job Tracker API
    - Built a production-ready REST API backend using Python, Flask, SQLAlchemy, and PostgreSQL with 95% Pytest coverage.
    - Containerized deployment with Docker and automated Git workflows on GitHub.
    Education
    B.Tech in Computer Science, 2025
    """

    weak_resume = """
    Rohan Verma
    rohan@example.com
    Summary
    Mechanical engineering graduate interested in office administration and basic spreadsheets.
    Skills
    Communication, Teamwork
    Projects
    CAD Modeling Project
    - Created 3D mechanical models for academic coursework.
    Education
    B.E. Mechanical Engineering, 2025
    """

    strong_parsed = parse_resume_structure(strong_resume)
    weak_parsed = parse_resume_structure(weak_resume)

    strong_res = analyze_resume_against_jd(
        strong_resume, strong_parsed, SAMPLE_JD, jd_parsed, use_transformer=False
    )
    weak_res = analyze_resume_against_jd(
        weak_resume, weak_parsed, SAMPLE_JD, jd_parsed, use_transformer=False
    )

    assert strong_res["overall_score"] >= 75.0
    assert weak_res["overall_score"] < 45.0
    assert strong_res["overall_score"] > weak_res["overall_score"] + 30
    assert len(strong_res["matched_skills"]) >= 6
    assert len(weak_res["missing_skills"]) >= 4


def test_partial_skill_matching_and_fresher_fairness():
    jd_text = """
    Backend Engineer (Fresher / 0-1 Years)
    Required: Python, Flask, REST API, PostgreSQL, Git
    """
    jd_parsed = parse_job_description(jd_text, "Backend Engineer")

    fresher_resume = """
    Ananya Rao
    ananya@example.com
    Skills
    Python, SQL, Git, HTML5, CSS3
    Projects
    Student Library System
    - Developed a command-line and SQLite database application in Python for tracking 500+ books.
    Campus Event Portal
    - Built responsive web pages and Python backend scripts with Git version control.
    Education
    B.Tech Computer Science, 2026
    """
    parsed = parse_resume_structure(fresher_resume)
    result = analyze_resume_against_jd(
        fresher_resume, parsed, jd_text, jd_parsed, use_transformer=False
    )

    partial_names = {p["name"] for p in result["partial_skills"]}
    assert "REST API" in partial_names or "Flask" in partial_names
    assert "PostgreSQL" in partial_names
    # Fresher with strong academic projects should receive fair project/experience relevance
    assert result["experience_score"] >= 45.0
    assert result["methodology"]["entry_level_adjusted"] is True


def test_pdf_and_docx_extraction_and_comparison_workflow(client):
    token = _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Upload original PDF resume (minimal skills)
    orig_text = """
    Aarav Sharma
    aarav@example.com | 9876543210
    Education
    B.Tech Computer Science, 2026
    Skills
    Python, SQL, Git
    Projects
    Student Attendance Tracker
    - Created a basic Python script using SQLite to log classroom attendance.
    """
    pdf_bytes = _make_pdf_bytes(orig_text)
    up1 = client.post(
        "/api/resume/upload",
        headers=headers,
        data={"file": (io.BytesIO(pdf_bytes), "resume_v1.pdf")},
        content_type="multipart/form-data",
    )
    assert up1.status_code == 201
    resume1 = up1.get_json()["resume"]
    assert resume1["version_number"] == 1
    assert "Python" in resume1["parsed_data"]["programming_languages"]

    # 2. Analyze original resume
    an1 = client.post(
        "/api/analyze",
        headers=headers,
        json={
            "resume_id": resume1["id"],
            "job_title": "Python Flask Developer",
            "company_name": "Acme Tech",
            "description": SAMPLE_JD,
        },
    )
    assert an1.status_code == 201
    report1 = an1.get_json()["report"]
    assert report1["analysis"]["ai_status"] == "unavailable"
    assert report1["analysis"]["ai_summary"] is None

    # 3. Upload improved DOCX resume against same JD via compare endpoint
    improved_text = """
    Aarav Sharma
    aarav@example.com | 9876543210
    Summary
    Aspiring Python Flask Developer with hands-on REST API, PostgreSQL, and Pytest experience.
    Education
    B.Tech Computer Science, 2026
    Skills
    Python, Flask, REST API, SQL, PostgreSQL, SQLAlchemy, Pytest, Git, GitHub, Docker
    Projects
    Resume Analyzer REST API
    - Engineered a Flask REST API service integrated with PostgreSQL via SQLAlchemy and tested with Pytest.
    - Containerized the backend using Docker and maintained CI workflows on GitHub.
    """
    docx_bytes = _make_docx_bytes(improved_text)
    up2 = client.post(
        "/api/resume/upload",
        headers=headers,
        data={
            "file": (io.BytesIO(docx_bytes), "resume_v2.docx"),
            "parent_resume_id": str(resume1["id"]),
        },
        content_type="multipart/form-data",
    )
    assert up2.status_code == 201
    resume2 = up2.get_json()["resume"]
    assert resume2["version_number"] == 2
    assert resume2["file_type"] == "docx"

    comp_resp = client.post(
        "/api/analysis/compare",
        headers=headers,
        json={
            "original_analysis_id": report1["id"],
            "updated_resume_id": resume2["id"],
        },
    )
    assert comp_resp.status_code == 201
    comp_data = comp_resp.get_json()["comparison"]
    assert comp_data["score_difference"] > 0
    assert "Flask" in comp_data["comparison"]["newly_matched_skills"]

    # Verify original report was preserved untouched
    orig_check = client.get(f"/api/analysis/{report1['id']}", headers=headers)
    assert orig_check.status_code == 200
    assert orig_check.get_json()["report"]["overall_score"] == report1["overall_score"]

    # 4. Verify PDF report download
    pdf_resp = client.get(f"/api/report/{report1['id']}/pdf", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.mimetype == "application/pdf"
    assert pdf_resp.data.startswith(b"%PDF")


def test_error_handling_and_auth_isolation(client):
    token1 = _register_and_login(client, "user1@example.com", "User One")
    token2 = _register_and_login(client, "user2@example.com", "User Two")

    # Duplicate email
    dup = client.post(
        "/api/auth/register",
        json={
            "full_name": "Dup User",
            "email": "user1@example.com",
            "password": "Password123",
            "confirm_password": "Password123",
        },
    )
    assert dup.status_code == 409

    # Unauthorized request
    unauth = client.get("/api/analysis/history")
    assert unauth.status_code == 401

    # Invalid file extension
    bad_file = client.post(
        "/api/resume/upload",
        headers={"Authorization": f"Bearer {token1}"},
        data={"file": (io.BytesIO(b"hello world"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert bad_file.status_code == 400

    # Empty/corrupted PDF
    bad_pdf = client.post(
        "/api/resume/upload",
        headers={"Authorization": f"Bearer {token1}"},
        data={"file": (io.BytesIO(b"%PDF-1.4 corrupted"), "broken.pdf")},
        content_type="multipart/form-data",
    )
    assert bad_pdf.status_code == 422

    # Short JD validation
    pdf_bytes = _make_pdf_bytes("John Doe\njohn@example.com\nSkills: Python, Flask, SQL\nEducation: B.Tech CS")
    up = client.post(
        "/api/resume/upload",
        headers={"Authorization": f"Bearer {token1}"},
        data={"file": (io.BytesIO(pdf_bytes), "john.pdf")},
        content_type="multipart/form-data",
    )
    res_id = up.get_json()["resume"]["id"]

    short_jd = client.post(
        "/api/analyze",
        headers={"Authorization": f"Bearer {token1}"},
        json={"resume_id": res_id, "description": "Need Python dev"},
    )
    assert short_jd.status_code == 400

    # Cross-user access denied
    other_user_get = client.get(
        f"/api/resume/{res_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert other_user_get.status_code == 404

    # Gemini missing key returns honest 503 instead of fake recommendations
    an = client.post(
        "/api/analyze",
        headers={"Authorization": f"Bearer {token1}"},
        json={"resume_id": res_id, "description": SAMPLE_JD},
    )
    an_id = an.get_json()["report"]["id"]
    rec_err = client.post(
        "/api/recommendations/generate",
        headers={"Authorization": f"Bearer {token1}"},
        json={"analysis_id": an_id},
    )
    assert rec_err.status_code == 503


def test_match_thresholds():
    assert classify_match_score(90) == "Excellent Match"
    assert classify_match_score(75) == "Good Match"
    assert classify_match_score(55) == "Moderate Match"
    assert classify_match_score(40) == "Needs Improvement"


def test_semantic_similarity_and_learning_progress_persistence(app_ctx, client):
    sim_match = compute_semantic_similarity(
        "Built Flask REST APIs with Python, PostgreSQL, and Pytest.",
        "Seeking Python Backend Developer skilled in Flask REST API and PostgreSQL.",
        use_transformer=False,
    )
    sim_mismatch = compute_semantic_similarity(
        "Trained culinary pastry chef specializing in sourdough baking.",
        "Seeking Python Backend Developer skilled in Flask REST API and PostgreSQL.",
        use_transformer=False,
    )
    assert sim_match["score"] > sim_mismatch["score"] + 25

    token = _register_and_login(client, "learner@example.com", "Learner User")
    headers = {"Authorization": f"Bearer {token}"}
    pdf_bytes = _make_pdf_bytes(
        "Learner User\nlearner@example.com\nSkills: Python, Git\nEducation: B.Tech CS"
    )
    up = client.post(
        "/api/resume/upload",
        headers=headers,
        data={"file": (io.BytesIO(pdf_bytes), "learner.pdf")},
        content_type="multipart/form-data",
    )
    res_id = up.get_json()["resume"]["id"]
    an = client.post(
        "/api/analyze",
        headers=headers,
        json={"resume_id": res_id, "description": SAMPLE_JD},
    )
    an_id = an.get_json()["report"]["id"]

    # Unconfigured Gemini returns honest 503 on learning generate
    learn_err = client.post(
        "/api/learning/generate",
        headers=headers,
        json={"analysis_id": an_id},
    )
    assert learn_err.status_code == 503

    # Verify DB-backed learning progress toggle endpoint
    with app_ctx.app_context():
        rm = LearningRoadmap(user_id=1, analysis_id=an_id, progress=0.0)
        rm.set_roadmap({"roadmap_title": "Test Plan", "weeks": []})
        db.session.add(rm)
        db.session.flush()
        item1 = LearningProgress(
            roadmap_id=rm.id, topic="Flask Routing", skill_name="Flask", week_label="Week 1"
        )
        item2 = LearningProgress(
            roadmap_id=rm.id, topic="REST Principles", skill_name="REST API", week_label="Week 2"
        )
        db.session.add_all([item1, item2])
        db.session.commit()
        item1_id = item1.id

    patch_resp = client.patch(
        "/api/learning/progress",
        headers=headers,
        json={"item_id": item1_id, "completion_status": True},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.get_json()["progress"] == 50.0


def _make_scanned_image_pdf_bytes(lines: list[str]) -> bytes:
    """Render resume text into a pure raster image PDF with zero selectable text layer."""
    img = Image.new("RGB", (1400, 1100), "white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except Exception:
        font = ImageFont.load_default()
    y = 50
    for ln in lines:
        draw.text((60, y), ln, fill="black", font=font)
        y += 52
    img_buf = io.BytesIO()
    img.save(img_buf, format="PNG")
    doc = pymupdf.open()
    page = doc.new_page(width=1400, height=1100)
    page.insert_image(page.rect, stream=img_buf.getvalue())
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_pdf_text_multipage_layout_password_and_logs(tmp_path, caplog):
    caplog.set_level(logging.INFO)

    # 1. Multi-page text PDF with 2-column layout on page 1 + extra section on page 2
    doc = pymupdf.open()
    p1 = doc.new_page(width=595, height=842)
    p1.insert_text((40, 50), "Kavya Menon — Software Engineer", fontsize=14)
    # Left column
    p1.insert_text((40, 120), "SKILLS", fontsize=11)
    p1.insert_text((40, 140), "Python, Flask, SQL", fontsize=10)
    p1.insert_text((40, 160), "PostgreSQL, Git, Docker", fontsize=10)
    # Right column
    p1.insert_text((310, 120), "EXPERIENCE", fontsize=11)
    p1.insert_text((310, 140), "Backend Intern at CloudNine", fontsize=10)
    p1.insert_text((310, 160), "Built REST API endpoints in Flask.", fontsize=10)
    # Page 2
    p2 = doc.new_page(width=595, height=842)
    p2.insert_text((40, 60), "PROJECTS", fontsize=11)
    p2.insert_text((40, 80), "ResumeIQ Capstone using Pytest and SQLAlchemy.", fontsize=10)

    multi_path = tmp_path / "multipage_resume.pdf"
    multi_path.write_bytes(doc.tobytes())
    doc.close()

    text, meta = extract_resume_text(multi_path, "pdf", display_name="multipage_resume.pdf")
    assert meta["page_count"] == 2
    assert meta["ocr_triggered"] is False
    assert "Kavya Menon" in text
    assert "PostgreSQL" in text
    assert "ResumeIQ Capstone" in text
    # Verify reading order keeps header before columns and page 1 before page 2
    assert text.index("Kavya Menon") < text.index("SKILLS") < text.index("ResumeIQ Capstone")

    # Verify logs include safe diagnostics without leaking candidate text
    log_text = caplog.text
    assert "multipage_resume.pdf" in log_text
    assert "pages=2" in log_text
    assert "ocr_triggered=False" in log_text
    assert "Kavya Menon" not in log_text

    # 2. Password-protected PDF
    locked_doc = pymupdf.open()
    lp = locked_doc.new_page()
    lp.insert_text((50, 50), "Secret Resume Content Python Flask SQL")
    locked_bytes = locked_doc.tobytes(
        encryption=pymupdf.PDF_ENCRYPT_AES_256,
        user_pw="secret123",
        owner_pw="owner123",
    )
    locked_doc.close()
    locked_path = tmp_path / "locked.pdf"
    locked_path.write_bytes(locked_bytes)
    with pytest.raises(ValueError, match="password-protected"):
        extract_resume_text(locked_path, "pdf", display_name="locked.pdf")

    # 3. Blank PDF (page with no text or images)
    blank_doc = pymupdf.open()
    blank_doc.new_page()
    blank_path = tmp_path / "blank.pdf"
    blank_path.write_bytes(blank_doc.tobytes())
    blank_doc.close()
    with pytest.raises(ValueError, match="empty, blank, or contains unreadable"):
        extract_resume_text(blank_path, "pdf", display_name="blank.pdf")


def test_scanned_image_pdf_ocr_fallback_and_analysis_pipeline(client):
    if not _resolve_tesseract_cmd():
        pytest.skip("Tesseract OCR binary is not installed in this environment")

    token = _register_and_login(client, "ocruser@example.com", "OCR Candidate")
    headers = {"Authorization": f"Bearer {token}"}

    scanned_pdf = _make_scanned_image_pdf_bytes(
        [
            "Vikram Patel",
            "vikram.patel@example.com | +91 9876543210",
            "Summary",
            "Computer Science graduate skilled in Python, Flask, REST API, and PostgreSQL.",
            "Skills",
            "Python, Flask, REST API, SQL, PostgreSQL, SQLAlchemy, Git, GitHub, Pytest, Docker",
            "Projects",
            "Resume Tracker Backend API",
            "- Built a Flask REST API service integrated with PostgreSQL and SQLAlchemy.",
            "- Added automated unit testing with Pytest and Git version control.",
            "Education",
            "B.Tech in Computer Science, 2026",
        ]
    )

    up = client.post(
        "/api/resume/upload",
        headers=headers,
        data={"file": (io.BytesIO(scanned_pdf), "scanned_resume.pdf")},
        content_type="multipart/form-data",
    )
    assert up.status_code == 201
    resume = up.get_json()["resume"]
    assert "Python" in resume["parsed_data"]["technical_skills"]
    assert "Flask" in resume["parsed_data"]["technical_skills"]

    # Confirm OCR-extracted resume content flows cleanly into AI matching engine
    an = client.post(
        "/api/analyze",
        headers=headers,
        json={"resume_id": resume["id"], "description": SAMPLE_JD},
    )
    assert an.status_code == 201
    report = an.get_json()["report"]
    assert report["overall_score"] > 50.0
    matched_names = {s["name"] for s in report["analysis"]["matched_skills"]}
    assert "Python" in matched_names
    assert "Flask" in matched_names
