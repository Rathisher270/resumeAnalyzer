import io
from datetime import datetime
from typing import Dict
from xml.sax.saxutils import escape
from reportlab.graphics.charts.barcharts import HorizontalBarChart
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#0f1f3d")
PURPLE = colors.HexColor("#6d28d9")
SLATE = colors.HexColor("#334155")
LIGHT_BG = colors.HexColor("#f8fafc")
BORDER = colors.HexColor("#cbd5e1")
GREEN = colors.HexColor("#059669")
AMBER = colors.HexColor("#d97706")
RED = colors.HexColor("#dc2626")


def _safe(text: str) -> str:
    return escape(str(text or ""))


def _score_bar_drawing(skill: float, semantic: float, exp: float, overall: float) -> Drawing:
    drawing = Drawing(450, 125)
    chart = HorizontalBarChart()
    chart.x = 135
    chart.y = 15
    chart.height = 95
    chart.width = 290
    chart.data = [[overall, skill, semantic, exp]]
    chart.categoryAxis.categoryNames = [
        "Overall Match",
        "Skill Coverage (50%)",
        "Semantic Match (30%)",
        "Projects & Exp (20%)",
    ]
    chart.categoryAxis.labels.fontSize = 8.5
    chart.categoryAxis.labels.fillColor = NAVY
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = 100
    chart.valueAxis.valueStep = 25
    chart.valueAxis.labels.fontSize = 8
    chart.bars[0].fillColor = PURPLE
    chart.barLabels.nudge = 8
    chart.barLabelFormat = "%.1f%%"
    chart.barLabels.fontSize = 8
    drawing.add(chart)
    return drawing


def build_analysis_pdf(
    report_dict: Dict,
    roadmap_dict: Dict | None = None,
) -> io.BytesIO:
    """Generate a professionally formatted ResumeIQ PDF report."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.6 * inch,
        title="ResumeIQ Analysis Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ResumeIQTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=NAVY,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ResumeIQSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=PURPLE,
        spaceAfter=14,
    )
    h2_style = ParagraphStyle(
        "ResumeIQH2",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=NAVY,
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "ResumeIQBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=SLATE,
        spaceAfter=5,
    )
    small_style = ParagraphStyle(
        "ResumeIQSmall",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=SLATE,
    )

    elements = []
    analysis = report_dict.get("analysis") or {}
    resume_data = (report_dict.get("resume") or {}).get("parsed_data") or {}
    jd_data = (report_dict.get("job_description") or {}).get("parsed_data") or {}
    recommendations = report_dict.get("recommendations")

    # Header
    elements.append(Paragraph("ResumeIQ — Career Readiness &amp; Job Match Report", title_style))
    elements.append(
        Paragraph(
            "Your Resume. Your Potential. Your Next Opportunity.",
            subtitle_style,
        )
    )

    created_raw = report_dict.get("created_at") or datetime.utcnow().isoformat()
    created_str = created_raw[:10]

    # Candidate & Target Job Metadata Table
    meta_rows = [
        [
            Paragraph("<b>Candidate</b>", small_style),
            Paragraph(_safe(resume_data.get("candidate_name") or "Not specified in resume"), small_style),
            Paragraph("<b>Target Role</b>", small_style),
            Paragraph(_safe(report_dict.get("job_title") or "Target Role"), small_style),
        ],
        [
            Paragraph("<b>Email</b>", small_style),
            Paragraph(_safe(resume_data.get("email") or "Not specified"), small_style),
            Paragraph("<b>Company</b>", small_style),
            Paragraph(_safe(report_dict.get("company_name") or "Not specified"), small_style),
        ],
        [
            Paragraph("<b>Resume File</b>", small_style),
            Paragraph(
                f"{_safe(report_dict.get('resume_filename'))} (v{report_dict.get('resume_version', 1)})",
                small_style,
            ),
            Paragraph("<b>Analysis Date</b>", small_style),
            Paragraph(_safe(created_str), small_style),
        ],
    ]
    meta_table = Table(meta_rows, colWidths=[1.05 * inch, 2.45 * inch, 1.05 * inch, 2.65 * inch])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
                ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(meta_table)
    elements.append(Spacer(1, 12))

    # Overall Score Summary
    overall = report_dict.get("overall_score", 0)
    category = report_dict.get("match_category", "")
    elements.append(Paragraph("1. Job Compatibility Score &amp; Breakdown", h2_style))
    score_banner = Table(
        [
            [
                Paragraph(
                    f"<b>Overall Match Score: {overall}%</b> — {_safe(category)}",
                    ParagraphStyle("ScoreBanner", parent=body_style, fontSize=12, textColor=NAVY),
                )
            ]
        ],
        colWidths=[7.2 * inch],
    )
    score_banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#ede9fe")),
                ("BOX", (0, 0), (-1, -1), 1, PURPLE),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    elements.append(score_banner)
    elements.append(Spacer(1, 8))
    elements.append(
        _score_bar_drawing(
            report_dict.get("skill_score", 0),
            report_dict.get("semantic_score", 0),
            report_dict.get("experience_score", 0),
            overall,
        )
    )

    ai_summary = analysis.get("ai_summary")
    if isinstance(ai_summary, dict):
        if ai_summary.get("short_explanation"):
            elements.append(Paragraph(f"<b>AI Summary:</b> {_safe(ai_summary['short_explanation'])}", body_style))
        if ai_summary.get("overall_suitability"):
            elements.append(Paragraph(_safe(ai_summary["overall_suitability"]), body_style))

    # Matched Skills
    elements.append(Paragraph("2. Matched Skills", h2_style))
    matched = analysis.get("matched_skills", [])
    if matched:
        rows = [[
            Paragraph("<b>Skill</b>", small_style),
            Paragraph("<b>Category</b>", small_style),
            Paragraph("<b>Found In</b>", small_style),
            Paragraph("<b>Match Rationale</b>", small_style),
        ]]
        for s in matched[:20]:
            rows.append([
                Paragraph(_safe(s.get("name")), small_style),
                Paragraph(_safe(s.get("category")), small_style),
                Paragraph(_safe(s.get("found_in")), small_style),
                Paragraph(_safe(s.get("why_matches")), small_style),
            ])
        tbl = Table(rows, colWidths=[1.3 * inch, 1.45 * inch, 1.35 * inch, 3.1 * inch])
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        # Override header text color inside paragraphs
        for cell in rows[0]:
            cell.style = ParagraphStyle("Hdr", parent=small_style, textColor=colors.white)
        elements.append(tbl)
    else:
        elements.append(Paragraph("No direct skill matches were detected against the target job description.", body_style))

    # Missing Skills
    elements.append(Paragraph("3. Missing Skills &amp; Skill Gaps", h2_style))
    missing = analysis.get("missing_skills", [])
    if missing:
        rows = [[
            Paragraph("<b>Skill</b>", ParagraphStyle("Hdr2", parent=small_style, textColor=colors.white)),
            Paragraph("<b>Importance</b>", ParagraphStyle("Hdr2", parent=small_style, textColor=colors.white)),
            Paragraph("<b>Gap Analysis &amp; How to Acquire</b>", ParagraphStyle("Hdr2", parent=small_style, textColor=colors.white)),
        ]]
        for s in missing[:20]:
            detail = f"<i>{_safe(s.get('gap_type'))}:</i> {_safe(s.get('why_not_found'))} <b>Next step:</b> {_safe(s.get('suggested_acquisition'))}"
            rows.append([
                Paragraph(_safe(s.get("name")), small_style),
                Paragraph(_safe(s.get("importance")), small_style),
                Paragraph(detail, small_style),
            ])
        tbl = Table(rows, colWidths=[1.4 * inch, 1.0 * inch, 4.8 * inch])
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(tbl)
    else:
        elements.append(Paragraph("No critical missing technical skills detected.", body_style))

    # Partially Matched Skills
    partial = analysis.get("partial_skills", [])
    if partial:
        elements.append(Paragraph("4. Partially Matched Skills", h2_style))
        for p in partial:
            elements.append(
                Paragraph(
                    f"• <b>{_safe(p.get('name'))}</b> (related: {_safe(p.get('related_resume_skill'))}): {_safe(p.get('explanation'))}",
                    body_style,
                )
            )

    # Strengths
    strengths = analysis.get("strengths", [])
    if strengths:
        elements.append(Paragraph("5. Identified Resume Strengths", h2_style))
        for st in strengths:
            elements.append(
                Paragraph(f"• <b>{_safe(st.get('area'))}:</b> {_safe(st.get('detail'))}", body_style)
            )

    # AI Recommendations if generated
    if isinstance(recommendations, dict):
        elements.append(Paragraph("6. AI Resume Improvement Suggestions", h2_style))
        prof_sum = recommendations.get("professional_summary") or {}
        if prof_sum.get("improved_summary"):
            elements.append(
                Paragraph(
                    f"<b>Suggested Professional Summary:</b> {_safe(prof_sum['improved_summary'])}",
                    body_style,
                )
            )
        for rec in recommendations.get("actionable_recommendations", [])[:8]:
            elements.append(
                Paragraph(
                    f"• <b>[{_safe(rec.get('priority', 'Medium'))}] {_safe(rec.get('current_issue'))}:</b> {_safe(rec.get('suggested_improvement'))}",
                    body_style,
                )
            )

    # Learning Roadmap if generated
    if isinstance(roadmap_dict, dict) and roadmap_dict.get("roadmap"):
        rm = roadmap_dict["roadmap"]
        elements.append(Paragraph("7. Personalized Learning Roadmap", h2_style))
        elements.append(
            Paragraph(
                f"<b>{_safe(rm.get('roadmap_title', 'Career Growth Plan'))}</b> (Completion: {roadmap_dict.get('progress', 0)}%)",
                body_style,
            )
        )
        for week in rm.get("weeks", []):
            topics_str = ", ".join(week.get("topics", []))
            elements.append(
                Paragraph(
                    f"• <b>{_safe(week.get('week_label'))} — {_safe(week.get('focus_skill'))}:</b> {_safe(week.get('learning_objective'))} <i>Topics: {_safe(topics_str)}</i>",
                    body_style,
                )
            )

    elements.append(Spacer(1, 14))
    elements.append(
        Paragraph(
            "Generated by ResumeIQ. Match scores are transparent NLP guidance metrics computed from resume content and target job requirements.",
            ParagraphStyle("Footer", parent=small_style, textColor=colors.gray),
        )
    )

    doc.build(elements)
    buffer.seek(0)
    return buffer
