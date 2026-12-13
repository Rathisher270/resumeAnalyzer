import io
import logging
import os
import re
import shutil
from pathlib import Path
from typing import Dict, List, Tuple
import pymupdf
from docx import Document
from PIL import Image
import pytesseract
from app.ai.skill_taxonomy import extract_skills_from_text

logger = logging.getLogger(__name__)

try:
    import spacy
    try:
        _NLP = spacy.load("en_core_web_sm")
    except Exception:
        _NLP = spacy.blank("en")
except Exception:
    _NLP = None


EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(
    r"(?:(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4,5})"
)
URL_RE = re.compile(r"https?://[^\s)]+|(?:github\.com|linkedin\.com)/[^\s)]+", re.I)

SECTION_HEADERS = {
    "summary": [
        "summary",
        "professional summary",
        "career objective",
        "objective",
        "profile",
        "about me",
    ],
    "education": [
        "education",
        "academic background",
        "academic qualifications",
        "qualifications",
    ],
    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "technologies",
        "tech stack",
        "skills & tools",
    ],
    "projects": [
        "projects",
        "academic projects",
        "personal projects",
        "key projects",
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
    ],
    "internships": [
        "internships",
        "internship experience",
        "industrial training",
    ],
    "certifications": [
        "certifications",
        "certificates",
        "licenses & certifications",
        "courses & certifications",
    ],
    "achievements": [
        "achievements",
        "awards",
        "honors",
        "extracurricular",
        "accomplishments",
    ],
}


def _alnum_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9]", text or ""))


def _resolve_tesseract_cmd() -> str | None:
    configured = os.getenv("TESSERACT_CMD", "").strip()
    try:
        from flask import current_app, has_app_context

        if has_app_context():
            configured = current_app.config.get("TESSERACT_CMD", "").strip() or configured
    except Exception:
        pass

    candidates = [
        configured,
        shutil.which("tesseract") or "",
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        str(Path.home() / "AppData" / "Local" / "Programs" / "Tesseract-OCR" / "tesseract.exe"),
    ]
    for cand in candidates:
        if cand and Path(cand).is_file():
            pytesseract.pytesseract.tesseract_cmd = cand
            return cand
    return None


def _extract_page_native_text(page: pymupdf.Page) -> str:
    """Extract text from a single PDF page preserving multi-column and header reading order."""
    page_width = float(page.rect.width or 600)
    page_height = float(page.rect.height or 800)

    blocks = page.get_text("blocks")
    # Block tuple: (x0, y0, x1, y1, text, block_no, block_type); block_type == 0 is text
    text_blocks = [
        b
        for b in blocks
        if len(b) >= 7
        and b[6] == 0
        and isinstance(b[4], str)
        and b[4].strip()
    ]

    ordered_chunks: List[str] = []
    if text_blocks:
        top_header_blocks = [
            b
            for b in text_blocks
            if b[1] < page_height * 0.28 and (b[2] - b[0]) > page_width * 0.55
        ]
        body_blocks = [b for b in text_blocks if b not in top_header_blocks]
        top_header_blocks.sort(key=lambda b: (round(b[1] / 6) * 6, round(b[0], 1)))

        left_col = [
            b
            for b in body_blocks
            if b[0] < page_width * 0.45 and b[2] < page_width * 0.60
        ]
        right_col = [b for b in body_blocks if b not in left_col]

        # Only treat as 2-column if both sides have multiple blocks with vertical overlap
        is_two_col = False
        if len(left_col) >= 2 and len(right_col) >= 2:
            left_y_min = min(b[1] for b in left_col)
            left_y_max = max(b[3] for b in left_col)
            right_y_min = min(b[1] for b in right_col)
            right_y_max = max(b[3] for b in right_col)
            overlap = min(left_y_max, right_y_max) - max(left_y_min, right_y_min)
            if overlap > 40:
                is_two_col = True

        if is_two_col:
            left_col.sort(key=lambda b: (round(b[1] / 6) * 6, round(b[0], 1)))
            right_col.sort(key=lambda b: (round(b[1] / 6) * 6, round(b[0], 1)))
            ordered = top_header_blocks + left_col + right_col
        else:
            all_sorted = sorted(
                text_blocks, key=lambda b: (round(b[1] / 6) * 6, round(b[0], 1))
            )
            ordered = all_sorted

        ordered_chunks.append("\n".join(b[4].strip() for b in ordered))
    else:
        fallback = page.get_text("text", sort=True).strip()
        if fallback:
            ordered_chunks.append(fallback)

    # Also capture interactive PDF form widget values if present
    try:
        widget_vals = []
        for widget in page.widgets() or []:
            val = getattr(widget, "field_value", None)
            if isinstance(val, str) and val.strip():
                widget_vals.append(val.strip())
        if widget_vals:
            ordered_chunks.append("\n".join(widget_vals))
    except Exception:
        pass

    return "\n".join(ordered_chunks).strip()


def _ocr_pdf_page(page: pymupdf.Page, dpi: int = 250) -> str:
    """Render a PDF page to an image and run Tesseract OCR."""
    scale = dpi / 72.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    text = pytesseract.image_to_string(img, config="--psm 3")
    return (text or "").strip()


def extract_text_from_pdf(file_path: Path, display_name: str = "") -> Tuple[str, Dict]:
    """Extract readable text from PDF with layout preservation and automatic Tesseract OCR fallback."""
    safe_label = Path(display_name or file_path.name).name
    page_count = 0
    ocr_triggered = False
    ocr_pages: List[int] = []

    try:
        pdf_bytes = file_path.read_bytes()
        if not pdf_bytes:
            raise ValueError("The uploaded PDF file is empty (0 bytes).")

        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
            if doc.is_encrypted:
                # Attempt empty password for owner-restricted (copy/print-locked) PDFs
                if doc.needs_pass and not doc.authenticate(""):
                    logger.warning(
                        "PDF extraction failed | file=%s | reason=password_protected",
                        safe_label,
                    )
                    raise ValueError(
                        "This PDF is password-protected. Please remove the password and upload an unlocked PDF."
                    )

            page_count = len(doc)
            if page_count == 0:
                logger.warning(
                    "PDF extraction failed | file=%s | pages=0 | reason=no_pages",
                    safe_label,
                )
                raise ValueError("The PDF file contains no pages.")

            native_page_texts: List[str] = []
            page_has_images: List[bool] = []
            for page in doc:
                txt = _extract_page_native_text(page)
                native_page_texts.append(txt)
                has_visual = bool(page.get_images(full=True) or page.get_drawings())
                page_has_images.append(has_visual)

            total_native_alnum = sum(_alnum_count(t) for t in native_page_texts)
            final_page_texts = list(native_page_texts)

            # Determine which pages need OCR:
            # 1) Whole-doc fallback if native extraction returned insufficient readable text
            # 2) Individual scanned image pages inside an otherwise text-based multi-page PDF
            pages_needing_ocr: List[int] = []
            if total_native_alnum < 40:
                pages_needing_ocr = list(range(page_count))
            else:
                for idx, txt in enumerate(native_page_texts):
                    if _alnum_count(txt) < 25 and page_has_images[idx]:
                        pages_needing_ocr.append(idx)

            if pages_needing_ocr:
                tesseract_cmd = _resolve_tesseract_cmd()
                if not tesseract_cmd:
                    logger.warning(
                        "PDF OCR needed but Tesseract unavailable | file=%s | pages=%d | native_alnum=%d",
                        safe_label,
                        page_count,
                        total_native_alnum,
                    )
                    if total_native_alnum < 40:
                        raise ValueError(
                            "This PDF appears to be scanned or image-based, and Tesseract OCR is not available on the server. Please install Tesseract OCR or upload a text-based PDF/DOCX."
                        )
                else:
                    ocr_triggered = True
                    for idx in pages_needing_ocr:
                        ocr_txt = _ocr_pdf_page(doc[idx])
                        if _alnum_count(ocr_txt) > _alnum_count(final_page_texts[idx]):
                            final_page_texts[idx] = ocr_txt
                            ocr_pages.append(idx + 1)

            full_text = "\n\n".join(t for t in final_page_texts if t).strip()
    except ValueError:
        raise
    except Exception as exc:
        logger.warning(
            "PDF extraction failed | file=%s | error_type=%s",
            safe_label,
            type(exc).__name__,
        )
        raise ValueError(
            "Unable to read this PDF file. It may be corrupted, damaged, or an unsupported format."
        ) from exc

    extracted_len = len(full_text)
    if _alnum_count(full_text) < 25:
        logger.warning(
            "PDF extraction failed | file=%s | pages=%d | extracted_len=%d | ocr_triggered=%s | reason=insufficient_text",
            safe_label,
            page_count,
            extracted_len,
            ocr_triggered,
        )
        raise ValueError(
            "Could not extract readable text from this PDF. The document appears empty, blank, or contains unreadable images."
        )

    logger.info(
        "PDF extraction succeeded | file=%s | pages=%d | extracted_len=%d | ocr_triggered=%s | ocr_pages=%s",
        safe_label,
        page_count,
        extracted_len,
        ocr_triggered,
        ocr_pages,
    )
    return full_text, {
        "page_count": page_count,
        "extracted_length": extracted_len,
        "ocr_triggered": ocr_triggered,
        "ocr_pages": ocr_pages,
    }


def extract_text_from_docx(file_path: Path) -> Tuple[str, Dict]:
    """Extract readable text from DOCX paragraphs and tables."""
    try:
        doc = Document(str(file_path))
    except Exception as exc:
        raise ValueError(
            "Unable to read this DOCX file. The document appears corrupted or invalid."
        ) from exc

    chunks: List[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            chunks.append(text)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                # Deduplicate merged cells
                deduped = list(dict.fromkeys(cells))
                chunks.append(" | ".join(deduped))

    full_text = "\n".join(chunks).strip()
    if len(full_text) < 40:
        raise ValueError(
            "The uploaded DOCX resume contains too little readable text. Please upload a complete resume."
        )
    return full_text, {"paragraph_count": len(doc.paragraphs), "table_count": len(doc.tables)}


def extract_resume_text(
    file_path: Path, ext: str, display_name: str = ""
) -> Tuple[str, Dict]:
    if ext == "pdf":
        return extract_text_from_pdf(file_path, display_name=display_name)
    if ext == "docx":
        text, meta = extract_text_from_docx(file_path)
        logger.info(
            "DOCX extraction succeeded | file=%s | extracted_len=%d",
            Path(display_name or file_path.name).name,
            len(text),
        )
        return text, meta
    raise ValueError(f"Unsupported file extension: {ext}")


def _clean_text(raw: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw.splitlines()]
    # Collapse excessive blank lines
    cleaned_lines: List[str] = []
    prev_blank = False
    for line in lines:
        if not line:
            if not prev_blank:
                cleaned_lines.append("")
            prev_blank = True
        else:
            cleaned_lines.append(line)
            prev_blank = False
    return "\n".join(cleaned_lines).strip()


def _detect_section(line: str) -> str | None:
    normalized = re.sub(r"[:|\-–—•]+$", "", line.strip()).strip().lower()
    if len(normalized) > 45 or not normalized:
        return None
    for sec_key, aliases in SECTION_HEADERS.items():
        if normalized in aliases:
            return sec_key
    return None


def _segment_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        sec = _detect_section(stripped)
        if sec:
            current = sec
            sections.setdefault(current, [])
            continue
        # Handle inline section headers like "Skills: Python, Flask" or "Summary: ..."
        inline_match = re.match(r"^([A-Za-z &/]{3,30}):\s+(.+)$", stripped)
        if inline_match:
            inline_sec = _detect_section(inline_match.group(1))
            if inline_sec:
                current = inline_sec
                sections.setdefault(current, []).append(inline_match.group(2).strip())
                continue
        sections.setdefault(current, []).append(stripped)
    return sections


def _extract_candidate_name(header_lines: List[str], full_text: str) -> str:
    # Look at the top 6 non-contact lines first
    for line in header_lines[:6]:
        if EMAIL_RE.search(line) or URL_RE.search(line):
            continue
        if re.search(r"\d{4,}", line):
            continue
        words = line.replace("|", " ").split()
        if 2 <= len(words) <= 4 and all(
            re.match(r"^[A-Za-z][A-Za-z.\-']+$", w) for w in words
        ):
            # Avoid picking section labels or role titles
            lowered = line.lower()
            if not any(
                kw in lowered
                for kw in ["resume", "curriculum", "vitae", "developer", "engineer", "student"]
            ):
                return line.strip()

    # Fallback to spaCy PERSON entity on top lines if available
    if _NLP is not None:
        doc = _NLP("\n".join(header_lines[:6]) or full_text[:400])
        for ent in getattr(doc, "ents", []):
            if ent.label_ == "PERSON" and 2 <= len(ent.text.split()) <= 4:
                return ent.text.strip()
    return ""


def _extract_phone(text: str) -> str:
    for match in PHONE_RE.finditer(text[:1200]):
        candidate = match.group(0).strip()
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 13:
            # Exclude year ranges like 2021-2025
            if not re.match(r"^(19|20)\d{2}[\s.-]*(19|20)\d{2}$", candidate):
                return candidate
    return ""


def _extract_education(sections: Dict[str, List[str]], text: str) -> List[str]:
    edu_lines = sections.get("education", [])
    if edu_lines:
        return edu_lines[:10]
    pattern = re.compile(
        r".*\b(B\.?Tech|B\.?E\.?|B\.?Sc|M\.?Tech|M\.?Sc|BCA|MCA|MBA|Bachelor|Master|University|College|CGPA|GPA)\b.*",
        re.IGNORECASE,
    )
    matches = [m.group(0).strip() for m in pattern.finditer(text)]
    return list(dict.fromkeys(matches))[:8]


def _extract_projects(sections: Dict[str, List[str]]) -> List[Dict]:
    proj_lines = sections.get("projects", [])
    if not proj_lines:
        return []

    projects: List[Dict] = []
    current_title = ""
    current_details: List[str] = []

    bullet_prefix = re.compile(r"^[•\-*▪◦>\d+.]+\s*")
    for line in proj_lines:
        is_bullet = bool(re.match(r"^[•\-*▪◦]", line))
        # Heuristic: non-bullet short line (or line with '|' / tech stack) is a project header
        if not is_bullet and len(line) <= 100 and (not current_title or len(current_details) >= 1):
            if current_title:
                desc = " ".join(current_details)
                techs = [s["name"] for s in extract_skills_from_text(f"{current_title} {desc}")]
                projects.append(
                    {
                        "title": current_title,
                        "description": desc,
                        "technologies": techs,
                    }
                )
            current_title = line
            current_details = []
        else:
            clean_line = bullet_prefix.sub("", line).strip()
            if clean_line:
                current_details.append(clean_line)

    if current_title:
        desc = " ".join(current_details)
        techs = [s["name"] for s in extract_skills_from_text(f"{current_title} {desc}")]
        projects.append(
            {
                "title": current_title,
                "description": desc,
                "technologies": techs,
            }
        )

    return projects[:8]


def _extract_experience_and_internships(
    sections: Dict[str, List[str]],
) -> Tuple[List[str], List[str]]:
    exp_lines = sections.get("experience", [])
    intern_lines = sections.get("internships", [])

    work_exp: List[str] = []
    internships: List[str] = list(intern_lines)

    for line in exp_lines:
        if "intern" in line.lower() and not intern_lines:
            internships.append(line)
        else:
            work_exp.append(line)

    return work_exp[:15], internships[:15]


def parse_resume_structure(raw_text: str) -> Dict:
    """Parse extracted resume text into structured factual candidate data without fabrication."""
    cleaned = _clean_text(raw_text)
    sections = _segment_sections(cleaned)
    header_lines = sections.get("header", [])

    email_match = EMAIL_RE.search(cleaned[:1500])
    email = email_match.group(0) if email_match else ""
    phone = _extract_phone(cleaned)
    name = _extract_candidate_name(header_lines, cleaned)

    all_skills = extract_skills_from_text(cleaned)
    programming_languages = [
        s["name"] for s in all_skills if s["category"] == "Programming Languages"
    ]
    soft_skills = [s["name"] for s in all_skills if s["category"] == "Soft Skills"]
    technical_skills = [
        s["name"]
        for s in all_skills
        if s["category"] not in {"Soft Skills"}
    ]

    # Annotate where each skill appeared in the resume
    skill_locations: Dict[str, List[str]] = {}
    for skill in all_skills:
        locs = []
        for sec_name, sec_lines in sections.items():
            sec_text = "\n".join(sec_lines)
            if any(
                s["name"] == skill["name"] for s in extract_skills_from_text(sec_text)
            ):
                locs.append(sec_name.replace("_", " ").title())
        skill_locations[skill["name"]] = locs or ["Resume Body"]

    education = _extract_education(sections, cleaned)
    projects = _extract_projects(sections)
    work_experience, internships = _extract_experience_and_internships(sections)
    certifications = sections.get("certifications", [])[:10]
    achievements = sections.get("achievements", [])[:10]
    summary_text = " ".join(sections.get("summary", []))

    # ATS structural signals
    present_sections = [k for k, v in sections.items() if k != "header" and v]
    bullet_lines = sum(
        1 for ln in cleaned.splitlines() if re.match(r"^[•\-*▪◦]", ln.strip())
    )
    has_metrics = bool(re.search(r"\b\d+(?:\.\d+)?%|\b\d+x\b|\b\d+\+\b", cleaned))

    return {
        "candidate_name": name,
        "email": email,
        "phone": phone,
        "summary": summary_text,
        "educational_qualifications": education,
        "technical_skills": technical_skills,
        "soft_skills": soft_skills,
        "programming_languages": programming_languages,
        "skills_detailed": all_skills,
        "skill_locations": skill_locations,
        "projects": projects,
        "work_experience": work_experience,
        "internships": internships,
        "certifications": certifications,
        "achievements": achievements,
        "sections_detected": present_sections,
        "ats_signals": {
            "word_count": len(cleaned.split()),
            "bullet_count": bullet_lines,
            "has_quantified_metrics": has_metrics,
            "has_summary": bool(summary_text),
            "has_projects": len(projects) > 0,
            "has_education": len(education) > 0,
            "has_skills_section": "skills" in present_sections,
        },
    }
