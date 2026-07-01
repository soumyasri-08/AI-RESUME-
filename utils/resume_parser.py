"""
resume_parser.py
Location: utils/resume_parser.py
Purpose: Extract text and structured sections from PDF and DOCX resumes.
"""

import re
import pdfplumber
import docx
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# Download required NLTK data
def download_nltk_data():
    packages = ['punkt', 'stopwords', 'averaged_perceptron_tagger', 'punkt_tab']
    for pkg in packages:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass

download_nltk_data()


# ─── Section Header Patterns ────────────────────────────────────────────────

SECTION_PATTERNS = {
    "education": [
        r'\b(education|academic|qualification|degree|university|college|school|gpa|cgpa)\b'
    ],
    "experience": [
        r'\b(experience|employment|work history|professional|internship|job|career|position|role)\b'
    ],
    "skills": [
        r'\b(skills|technical skills|core competencies|expertise|technologies|tools|languages|frameworks)\b'
    ],
    "projects": [
        r'\b(projects|project|portfolio|work|development|built|created|developed)\b'
    ],
    "certifications": [
        r'\b(certifications|certificates|certified|credential|license|accreditation|courses)\b'
    ],
    "achievements": [
        r'\b(achievements|awards|honors|recognition|accomplishments|accolades|prizes)\b'
    ],
    "summary": [
        r'\b(summary|objective|profile|about|overview|introduction|career objective)\b'
    ],
    "contact": [
        r'\b(contact|phone|email|address|linkedin|github|portfolio|website)\b'
    ],
}


def extract_text_from_pdf(file) -> str:
    """Extract all text from a PDF file object."""
    text = ""
    try:
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        text = f"Error reading PDF: {str(e)}"
    return text.strip()


def extract_text_from_docx(file) -> str:
    """Extract all text from a DOCX file object."""
    text = ""
    try:
        document = docx.Document(file)
        for para in document.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
        # Also extract text from tables
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + " "
                text += "\n"
    except Exception as e:
        text = f"Error reading DOCX: {str(e)}"
    return text.strip()


def extract_text(file, file_type: str) -> str:
    """Route to the correct extractor based on file type."""
    if file_type == "pdf":
        return extract_text_from_pdf(file)
    elif file_type in ("docx", "doc"):
        return extract_text_from_docx(file)
    return ""


def detect_sections(text: str) -> dict:
    """
    Identify which resume sections are present.
    Returns a dict mapping section name → True/False.
    """
    text_lower = text.lower()
    detected = {}
    for section, patterns in SECTION_PATTERNS.items():
        found = any(re.search(p, text_lower) for p in patterns)
        detected[section] = found
    return detected


def extract_section_content(text: str) -> dict:
    """
    Attempt to split resume text into rough section blobs.
    Returns dict of section_name → content_string.
    """
    lines = text.split("\n")
    sections = {k: [] for k in SECTION_PATTERNS}
    current_section = "other"
    section_map = {}

    for line in lines:
        line_lower = line.lower().strip()
        assigned = False
        for section, patterns in SECTION_PATTERNS.items():
            if any(re.search(p, line_lower) for p in patterns) and len(line_lower) < 60:
                current_section = section
                assigned = True
                break
        if not assigned and current_section in sections:
            sections[current_section].append(line)

    # Join lines per section
    for k, v in sections.items():
        section_map[k] = "\n".join(v).strip()

    return section_map


def extract_email(text: str) -> str:
    pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    pattern = r'(\+?\d[\d\s\-().]{7,15}\d)'
    match = re.search(pattern, text)
    return match.group(0).strip() if match else ""


def extract_name(text: str) -> str:
    """Heuristic: first non-empty line is often the candidate's name."""
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped and len(stripped.split()) <= 5 and not re.search(r'[@|http|www]', stripped):
            return stripped
    return "Unknown"


def extract_linkedin(text: str) -> str:
    match = re.search(r'linkedin\.com/in/[\w\-]+', text, re.IGNORECASE)
    return "https://" + match.group(0) if match else ""


def extract_github(text: str) -> str:
    match = re.search(r'github\.com/[\w\-]+', text, re.IGNORECASE)
    return "https://" + match.group(0) if match else ""


def parse_resume(file, file_type: str) -> dict:
    """
    Full parse pipeline.
    Returns a rich dict with text, metadata, and section flags.
    """
    text = extract_text(file, file_type)
    sections_present = detect_sections(text)
    section_content = extract_section_content(text)

    return {
        "raw_text": text,
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "linkedin": extract_linkedin(text),
        "github": extract_github(text),
        "sections_present": sections_present,
        "section_content": section_content,
        "word_count": len(text.split()),
        "char_count": len(text),
    }
