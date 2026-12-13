import re
from typing import Dict, List
from app.ai.skill_taxonomy import extract_skills_from_text

PREFERRED_MARKERS = re.compile(
    r"\b(preferred|nice to have|nice-to-have|bonus|plus|good to have|desired|optional)\b",
    re.IGNORECASE,
)
REQUIRED_MARKERS = re.compile(
    r"\b(required|must have|must-have|mandatory|essential|minimum qualifications|core skills|requirements)\b",
    re.IGNORECASE,
)
EDU_LINE_RE = re.compile(
    r".*\b(bachelor|master|b\.?tech|b\.?e\.?|m\.?tech|bca|mca|computer science|engineering|degree|graduate)\b.*",
    re.IGNORECASE,
)
EXP_LINE_RE = re.compile(
    r".*\b(\d+\+?\s*(?:-\s*\d+\s*)?years?|fresher|entry[- ]level|junior|0-\d+\s*years|new grad|graduate)\b.*",
    re.IGNORECASE,
)
RESP_SECTION_RE = re.compile(
    r"^(?:responsibilities|key responsibilities|what you(?:'ll| will) do|role overview|duties)\b",
    re.IGNORECASE,
)


def parse_job_description(
    description: str, job_title: str = "", company_name: str = ""
) -> Dict:
    """Extract structured requirements, skills, qualifications, and experience level from a JD."""
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in description.splitlines() if ln.strip()]

    required_chunks: List[str] = []
    preferred_chunks: List[str] = []
    responsibilities: List[str] = []
    educational_qualifications: List[str] = []
    experience_requirements: List[str] = []

    current_bucket = "required"
    in_resp_section = False

    for line in lines:
        if PREFERRED_MARKERS.search(line) and len(line) < 90:
            current_bucket = "preferred"
            in_resp_section = False
        elif REQUIRED_MARKERS.search(line) and len(line) < 90:
            current_bucket = "required"
            in_resp_section = False
        elif RESP_SECTION_RE.search(line):
            in_resp_section = True
            current_bucket = "required"
            continue

        if PREFERRED_MARKERS.search(line):
            preferred_chunks.append(line)
        elif current_bucket == "preferred":
            preferred_chunks.append(line)
        else:
            required_chunks.append(line)

        if in_resp_section or line.startswith(("-", "•", "*")):
            cleaned_line = re.sub(r"^[•\-*▪◦]+\s*", "", line).strip()
            if len(cleaned_line) > 20 and in_resp_section:
                responsibilities.append(cleaned_line)

        if EDU_LINE_RE.match(line):
            educational_qualifications.append(line)
        if EXP_LINE_RE.match(line):
            experience_requirements.append(line)

    req_text = "\n".join(required_chunks) if required_chunks else description
    pref_text = "\n".join(preferred_chunks)

    req_skills_raw = extract_skills_from_text(req_text)
    pref_skills_raw = extract_skills_from_text(pref_text)

    req_names = {s["name"] for s in req_skills_raw}
    required_technical_skills = [
        s["name"] for s in req_skills_raw if s["category"] != "Soft Skills"
    ]
    preferred_skills = [
        s["name"]
        for s in pref_skills_raw
        if s["name"] not in req_names and s["category"] != "Soft Skills"
    ]

    all_skills = extract_skills_from_text(description)
    soft_skills = [s["name"] for s in all_skills if s["category"] == "Soft Skills"]
    tools_and_technologies = [
        s["name"]
        for s in all_skills
        if s["category"]
        in {"Cloud, DevOps & Tools", "Databases & ORMs", "Web & Backend Frameworks"}
    ]

    # Detect whether role is entry-level / fresher friendly
    lowered_full = f"{job_title} {description}".lower()
    years_matches = [int(y) for y in re.findall(r"(\d+)\s*\+?\s*years?", lowered_full)]
    min_years = min(years_matches) if years_matches else 0
    is_entry_level = (
        any(
            kw in lowered_full
            for kw in [
                "fresher",
                "entry level",
                "entry-level",
                "intern",
                "graduate",
                "0-1 year",
                "0-2 year",
                "junior",
            ]
        )
        or min_years <= 1
    )

    return {
        "job_title": job_title or "Target Role",
        "company_name": company_name,
        "required_technical_skills": required_technical_skills,
        "preferred_skills": preferred_skills,
        "soft_skills": soft_skills,
        "educational_qualifications": list(dict.fromkeys(educational_qualifications))[:6],
        "experience_requirements": list(dict.fromkeys(experience_requirements))[:6],
        "job_responsibilities": responsibilities[:10],
        "tools_and_technologies": tools_and_technologies,
        "is_entry_level": is_entry_level,
        "min_years_requested": min_years,
    }
