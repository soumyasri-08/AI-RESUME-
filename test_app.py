import sys, os
sys.path.insert(0, '.')

from utils.resume_parser import parse_resume
from utils.ats_scorer import compute_ats_score, compute_jd_match
from utils.skill_extractor import extract_skills, get_all_skills_flat, get_career_recommendations
from utils.database import init_db, save_analysis, get_stats
from utils.charts import gauge_chart, score_breakdown_bar
from utils.pdf_report import generate_pdf_report
print("Import test: PASSED")

sample_text = """John Smith | john@example.com | +1-555-123-4567 | linkedin.com/in/johnsmith | github.com/johnsmith

EDUCATION
B.Tech Computer Science | ABC University | 2020-2024 | CGPA: 8.5

SKILLS
Python, JavaScript, React, Node.js, SQL, MongoDB, Docker, Git, Machine Learning, TensorFlow

EXPERIENCE
Software Engineer Intern | XYZ Corp | June 2023 - August 2023
Developed REST API endpoints using Python Flask, reducing response time by 35 percent
Built React dashboard that improved user engagement by 40 percent
Deployed services on AWS EC2 and S3

PROJECTS
AI Chatbot using Python, TensorFlow, NLP
Built a customer service chatbot that automated 60 percent of support tickets
Implemented using BERT model with 92 percent accuracy

CERTIFICATIONS
AWS Certified Developer 2023
Google Cloud Professional 2023

ACHIEVEMENTS
Winner of State-Level Hackathon 2023
Published research paper on NLP at IEEE conference
"""

skills_by_cat = extract_skills(sample_text)
all_skills = get_all_skills_flat(skills_by_cat)
print("Skill extraction: PASSED - Found", len(all_skills), "skills")

parsed = {
    "raw_text": sample_text, "name": "John Smith", "email": "john@example.com",
    "phone": "+1-555-123-4567", "linkedin": "linkedin.com/in/johnsmith",
    "github": "github.com/johnsmith", "word_count": len(sample_text.split()),
    "char_count": len(sample_text),
    "sections_present": {
        "education": True, "experience": True, "skills": True,
        "projects": True, "certifications": True, "achievements": True,
        "summary": False, "contact": True
    }
}

ats = compute_ats_score(parsed, all_skills)
print("ATS Score: PASSED - Score =", ats["total_score"], "/ 100")

jd = "Python developer with React, Node.js, AWS, Docker, Machine Learning experience."
jd_result = compute_jd_match(sample_text, jd)
print("JD Match: PASSED - Similarity =", jd_result["similarity"])

recs = get_career_recommendations(skills_by_cat)
print("Career Recs: PASSED - Top role =", recs[0]["role"])

init_db()
aid = save_analysis("John Smith", "john@example.com", "resume.pdf",
                    ats["total_score"], all_skills, parsed["sections_present"],
                    jd_result["similarity"], recs[0]["role"])
stats = get_stats()
print("Database: PASSED - ID=", aid, "total=", stats["total_analyses"])

fig1 = gauge_chart(ats["total_score"])
fig2 = score_breakdown_bar(ats["breakdown"])
print("Charts: PASSED")

pdf = generate_pdf_report(
    parsed=parsed, ats_result=ats, skills_by_category=skills_by_cat,
    jd_match=jd_result, summary="John is a skilled engineer.",
    suggestions="1. Add more metrics.",
    interview_qs={"hr": ["Tell me about yourself."], "technical": ["Explain REST."], "project": ["Describe your chatbot."]},
    target_role=recs[0]["role"]
)
print("PDF Report: PASSED -", len(pdf), "bytes")
print()
print("ALL TESTS PASSED - Run: streamlit run app.py")
