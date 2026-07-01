"""
ats_scorer.py
Location: utils/ats_scorer.py
Purpose: Compute an ATS score (0-100) from a resume's text and metadata.
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


# ─── Scoring Weights ─────────────────────────────────────────────────────────

WEIGHTS = {
    "contact_info":        10,   # email, phone
    "sections_present":    20,   # education, experience, skills, etc.
    "keyword_density":     15,   # action verbs & power words
    "length_quality":      10,   # ideal word count range
    "skill_count":         15,   # number of skills detected
    "quantified_impact":   15,   # numbers / metrics in bullets
    "format_quality":       5,   # no tables/columns detected (simple text)
    "education_present":    5,   # has education
    "project_present":      5,   # has projects
}

POWER_VERBS = [
    "achieved", "built", "created", "delivered", "designed", "developed",
    "engineered", "executed", "improved", "increased", "led", "managed",
    "optimized", "reduced", "streamlined", "launched", "deployed", "automated",
    "architected", "collaborated", "mentored", "implemented", "analyzed",
    "integrated", "maintained", "migrated", "scaled", "researched", "established",
]

ACTION_WORDS = [
    "responsible", "worked", "helped", "assisted", "participated",
    "involved", "used", "completed", "did",
]

NUMBER_PATTERN = re.compile(r'\b\d+[%x]?\b|\b\d+\s*(percent|million|billion|k|x)\b', re.IGNORECASE)


def score_contact_info(parsed: dict) -> tuple[int, str]:
    score = 0
    tips = []
    if parsed.get("email"):
        score += 5
    else:
        tips.append("Add a professional email address.")
    if parsed.get("phone"):
        score += 3
    else:
        tips.append("Add a phone number.")
    if parsed.get("linkedin"):
        score += 1
    else:
        tips.append("Add your LinkedIn profile URL.")
    if parsed.get("github"):
        score += 1
    else:
        tips.append("Add your GitHub profile URL.")
    return min(score, WEIGHTS["contact_info"]), tips


def score_sections(sections_present: dict) -> tuple[int, str]:
    key_sections = ["education", "experience", "skills", "projects", "certifications"]
    found = sum(1 for s in key_sections if sections_present.get(s))
    score = int((found / len(key_sections)) * WEIGHTS["sections_present"])
    tips = []
    for s in key_sections:
        if not sections_present.get(s):
            tips.append(f"Add a dedicated '{s.title()}' section.")
    return score, tips


def score_keyword_density(text: str) -> tuple[int, str]:
    text_lower = text.lower()
    verb_hits = sum(1 for v in POWER_VERBS if v in text_lower)
    ratio = min(verb_hits / 10.0, 1.0)
    score = int(ratio * WEIGHTS["keyword_density"])
    tips = []
    if verb_hits < 5:
        tips.append("Use more action verbs (e.g., 'developed', 'optimized', 'led').")
    return score, tips


def score_length(text: str) -> tuple[int, str]:
    word_count = len(text.split())
    tips = []
    if 300 <= word_count <= 800:
        score = WEIGHTS["length_quality"]
    elif 200 <= word_count < 300 or 800 < word_count <= 1000:
        score = int(WEIGHTS["length_quality"] * 0.7)
        tips.append("Aim for 300–800 words for an optimal resume length.")
    else:
        score = int(WEIGHTS["length_quality"] * 0.4)
        if word_count < 200:
            tips.append("Resume is too short. Expand on your experience and projects.")
        else:
            tips.append("Resume may be too long. Trim to fit 1–2 pages.")
    return score, tips


def score_skills(skills: list) -> tuple[int, str]:
    count = len(skills)
    ratio = min(count / 15.0, 1.0)
    score = int(ratio * WEIGHTS["skill_count"])
    tips = []
    if count < 5:
        tips.append("List more technical and soft skills.")
    return score, tips


def score_quantified_impact(text: str) -> tuple[int, str]:
    hits = len(NUMBER_PATTERN.findall(text))
    ratio = min(hits / 8.0, 1.0)
    score = int(ratio * WEIGHTS["quantified_impact"])
    tips = []
    if hits < 3:
        tips.append("Quantify achievements (e.g., 'Reduced load time by 40%', 'Led a team of 5').")
    return score, tips


def score_format(text: str) -> tuple[int, str]:
    # Simple heuristic: if the text is coherent (not garbled), reward full marks
    score = WEIGHTS["format_quality"]
    tips = []
    if len(text) < 100:
        score = 0
        tips.append("Resume text could not be parsed cleanly. Avoid complex tables/columns.")
    return score, tips


def score_education(sections_present: dict) -> tuple[int, str]:
    score = WEIGHTS["education_present"] if sections_present.get("education") else 0
    tips = [] if score else ["Add an Education section with your degree and institution."]
    return score, tips


def score_projects(sections_present: dict) -> tuple[int, str]:
    score = WEIGHTS["project_present"] if sections_present.get("projects") else 0
    tips = [] if score else ["Add a Projects section to showcase your practical work."]
    return score, tips


def compute_ats_score(parsed: dict, skills: list) -> dict:
    """
    Returns a dict with:
      - total_score (int 0-100)
      - breakdown (dict category → score)
      - tips (list of improvement suggestions)
    """
    text = parsed.get("raw_text", "")
    sections = parsed.get("sections_present", {})

    s_contact, t_contact   = score_contact_info(parsed)
    s_sections, t_sections = score_sections(sections)
    s_keywords, t_keywords = score_keyword_density(text)
    s_length, t_length     = score_length(text)
    s_skills, t_skills     = score_skills(skills)
    s_quant, t_quant       = score_quantified_impact(text)
    s_format, t_format     = score_format(text)
    s_edu, t_edu           = score_education(sections)
    s_proj, t_proj         = score_projects(sections)

    total = (s_contact + s_sections + s_keywords + s_length +
             s_skills + s_quant + s_format + s_edu + s_proj)

    breakdown = {
        "Contact Info":        s_contact,
        "Sections Present":    s_sections,
        "Power Keywords":      s_keywords,
        "Resume Length":       s_length,
        "Skill Count":         s_skills,
        "Quantified Impact":   s_quant,
        "Format Quality":      s_format,
        "Education":           s_edu,
        "Projects":            s_proj,
    }

    all_tips = (t_contact + t_sections + t_keywords + t_length +
                t_skills + t_quant + t_format + t_edu + t_proj)

    return {
        "total_score": total,
        "breakdown": breakdown,
        "tips": all_tips,
        "max_possible": sum(WEIGHTS.values()),
    }


def compute_jd_match(resume_text: str, jd_text: str) -> dict:
    """
    Compare resume against job description using TF-IDF cosine similarity.
    Returns similarity score, matching keywords, and missing keywords.
    """
    if not jd_text.strip():
        return {"similarity": 0, "matching_keywords": [], "missing_keywords": []}

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        similarity_pct = round(float(similarity) * 100, 2)
    except Exception:
        similarity_pct = 0.0

    # Extract keywords from JD
    jd_words = set(re.findall(r'\b[a-zA-Z][a-zA-Z+#.]{2,}\b', jd_text.lower()))
    resume_words = set(re.findall(r'\b[a-zA-Z][a-zA-Z+#.]{2,}\b', resume_text.lower()))

    stop = {"the", "and", "for", "with", "are", "this", "that", "you", "have",
            "will", "your", "our", "from", "not", "but", "can", "all", "has",
            "been", "they", "their", "its", "about", "which", "more", "also"}
    jd_words -= stop
    resume_words -= stop

    matching = sorted(jd_words & resume_words)
    missing = sorted(jd_words - resume_words)

    # Keep only meaningful (length > 3) words
    matching = [w for w in matching if len(w) > 3][:30]
    missing  = [w for w in missing  if len(w) > 3][:30]

    return {
        "similarity": similarity_pct,
        "matching_keywords": matching,
        "missing_keywords":  missing,
    }
