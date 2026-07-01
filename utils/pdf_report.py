"""
pdf_report.py
Location: utils/pdf_report.py
Purpose: Generate a downloadable PDF report of the resume analysis using ReportLab.
"""

import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


# ─── Color Palette ───────────────────────────────────────────────────────────
PRIMARY    = colors.HexColor("#6C63FF")
SECONDARY  = colors.HexColor("#48CAE4")
DARK_BG    = colors.HexColor("#1E1E2E")
CARD_BG    = colors.HexColor("#2A2A3E")
SUCCESS    = colors.HexColor("#06D6A0")
WARNING    = colors.HexColor("#FFD166")
DANGER     = colors.HexColor("#EF476F")
TEXT_LIGHT = colors.HexColor("#E0E0FF")
WHITE      = colors.white
GREY       = colors.HexColor("#888888")


def _score_color(score: int) -> colors.Color:
    if score >= 75:
        return SUCCESS
    elif score >= 50:
        return WARNING
    return DANGER


def _build_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=WHITE,
        alignment=TA_CENTER,
        spaceAfter=6,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        "SubTitle",
        parent=styles["Normal"],
        fontSize=12,
        textColor=SECONDARY,
        alignment=TA_CENTER,
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=PRIMARY,
        fontName="Helvetica-Bold",
        spaceBefore=14,
        spaceAfter=6,
        borderPad=4,
    ))
    styles.add(ParagraphStyle(
        "BodyLight",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#333333"),
        spaceAfter=4,
        leading=16,
    ))
    styles.add(ParagraphStyle(
        "SmallGrey",
        parent=styles["Normal"],
        fontSize=8,
        textColor=GREY,
        alignment=TA_RIGHT,
    ))
    styles.add(ParagraphStyle(
        "BulletItem",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#333333"),
        leftIndent=16,
        bulletIndent=4,
        spaceAfter=3,
    ))
    styles.add(ParagraphStyle(
        "ScoreBig",
        parent=styles["Normal"],
        fontSize=36,
        textColor=PRIMARY,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    ))
    return styles


def generate_pdf_report(
    parsed: dict,
    ats_result: dict,
    skills_by_category: dict,
    jd_match: dict | None,
    summary: str,
    suggestions: str,
    interview_qs: dict,
    target_role: str = "",
) -> bytes:
    """
    Build the full PDF report and return as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="AI Resume Analysis Report",
        author="AI Resume Analyzer",
    )

    styles = _build_styles()
    story = []

    # ── Header Block ─────────────────────────────────────────────────────────
    header_data = [[
        Paragraph("🎯 AI Resume Analyzer", styles["ReportTitle"]),
    ]]
    header_table = Table(header_data, colWidths=[doc.width])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK_BG),
        ("TOPPADDING",    (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
        ("ROUNDEDCORNERS", [8]),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        f"Report generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        styles["SmallGrey"],
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=8))

    # ── Candidate Info ────────────────────────────────────────────────────────
    story.append(Paragraph("👤 Candidate Profile", styles["SectionHeader"]))
    info_rows = [
        ["Name",   parsed.get("name", "N/A")],
        ["Email",  parsed.get("email", "N/A")],
        ["Phone",  parsed.get("phone", "N/A")],
        ["LinkedIn", parsed.get("linkedin", "N/A") or "Not provided"],
        ["GitHub",   parsed.get("github",   "N/A") or "Not provided"],
        ["Target Role", target_role or "Not specified"],
    ]
    info_table = Table(
        [[Paragraph(f"<b>{r[0]}</b>", styles["BodyLight"]),
          Paragraph(str(r[1]),         styles["BodyLight"])]
         for r in info_rows],
        colWidths=[4 * cm, doc.width - 4 * cm],
    )
    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F0EEFF")),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1),
         [colors.white, colors.HexColor("#FAFAFA")]),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── ATS Score ─────────────────────────────────────────────────────────────
    score = ats_result["total_score"]
    story.append(Paragraph("📊 ATS Score Overview", styles["SectionHeader"]))

    score_color = _score_color(score)
    score_data = [[
        Paragraph(f"<font color='{score_color.hexval()}'><b>{score}</b></font>/100",
                  styles["ScoreBig"]),
    ]]
    score_table = Table(score_data, colWidths=[doc.width])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F5FF")),
        ("TOPPADDING",    (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("BOX", (0, 0), (-1, -1), 1, PRIMARY),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 0.3 * cm))

    # Score breakdown table
    breakdown = ats_result.get("breakdown", {})
    bd_data = [["Category", "Score", "Max"]]
    max_weights = {
        "Contact Info": 10, "Sections Present": 20, "Power Keywords": 15,
        "Resume Length": 10, "Skill Count": 15, "Quantified Impact": 15,
        "Format Quality": 5,  "Education": 5,  "Projects": 5,
    }
    for cat, s in breakdown.items():
        bd_data.append([cat, str(s), str(max_weights.get(cat, "-"))])

    bd_table = Table(bd_data, colWidths=[doc.width * 0.6, doc.width * 0.2, doc.width * 0.2])
    bd_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  PRIMARY),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  10),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F5FF")]),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("ALIGN",         (1, 0), (-1, -1), "CENTER"),
    ]))
    story.append(bd_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── AI Summary ────────────────────────────────────────────────────────────
    if summary and not summary.startswith("⚠️"):
        story.append(Paragraph("🤖 AI-Generated Resume Summary", styles["SectionHeader"]))
        story.append(Paragraph(summary, styles["BodyLight"]))
        story.append(Spacer(1, 0.4 * cm))

    # ── Skills ────────────────────────────────────────────────────────────────
    story.append(Paragraph("💼 Detected Skills", styles["SectionHeader"]))
    for cat, skills in skills_by_category.items():
        if skills:
            story.append(Paragraph(f"<b>{cat}</b>", styles["BodyLight"]))
            skills_text = " • ".join(s.title() for s in skills)
            story.append(Paragraph(skills_text, styles["BulletItem"]))
    story.append(Spacer(1, 0.4 * cm))

    # ── JD Match ──────────────────────────────────────────────────────────────
    if jd_match and jd_match.get("similarity", 0) > 0:
        story.append(Paragraph("🎯 Job Description Match", styles["SectionHeader"]))
        sim = jd_match["similarity"]
        story.append(Paragraph(f"<b>Match Score:</b> {sim}%", styles["BodyLight"]))
        if jd_match.get("matching_keywords"):
            kw = ", ".join(jd_match["matching_keywords"][:20])
            story.append(Paragraph(f"<b>✅ Matching Keywords:</b> {kw}", styles["BodyLight"]))
        if jd_match.get("missing_keywords"):
            mk = ", ".join(jd_match["missing_keywords"][:20])
            story.append(Paragraph(f"<b>❌ Missing Keywords:</b> {mk}", styles["BodyLight"]))
        story.append(Spacer(1, 0.4 * cm))

    # ── Improvement Suggestions ───────────────────────────────────────────────
    if suggestions and not suggestions.startswith("⚠️"):
        story.append(Paragraph("✨ Improvement Suggestions", styles["SectionHeader"]))
        for line in suggestions.split("\n"):
            line = line.strip()
            if line:
                story.append(Paragraph(line, styles["BulletItem"]))
        story.append(Spacer(1, 0.4 * cm))

    # ── Interview Questions ───────────────────────────────────────────────────
    if interview_qs and not interview_qs.get("error"):
        story.append(Paragraph("🎤 Interview Questions", styles["SectionHeader"]))
        q_map = {
            "hr": "HR / Behavioral",
            "technical": "Technical",
            "project": "Project-Based",
        }
        for key, label in q_map.items():
            qs = interview_qs.get(key, [])
            if qs:
                story.append(Paragraph(f"<b>{label} Questions</b>", styles["BodyLight"]))
                for i, q in enumerate(qs, 1):
                    story.append(Paragraph(f"{i}. {q}", styles["BulletItem"]))
                story.append(Spacer(1, 0.2 * cm))

    # ── ATS Tips ─────────────────────────────────────────────────────────────
    tips = ats_result.get("tips", [])
    if tips:
        story.append(Paragraph("🔧 ATS Improvement Tips", styles["SectionHeader"]))
        for tip in tips:
            story.append(Paragraph(f"• {tip}", styles["BulletItem"]))
        story.append(Spacer(1, 0.4 * cm))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=GREY, spaceBefore=12))
    story.append(Paragraph(
        "Generated by AI Resume Analyzer — Powered by Google Gemini Free API",
        ParagraphStyle("Footer", parent=styles["Normal"],
                       fontSize=8, textColor=GREY, alignment=TA_CENTER),
    ))

    doc.build(story)
    return buffer.getvalue()
