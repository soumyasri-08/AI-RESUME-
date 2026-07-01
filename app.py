"""
app.py
Location: / (root)
Purpose: Main Streamlit application — AI Resume Analyzer & ATS Score Checker.
         Customized with a clean black background, white text, Calibri font, and zero emojis.
Run with: streamlit run app.py
"""

import streamlit as st
import sys, os, io, time

# ── Path setup ───────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from utils.resume_parser  import parse_resume
from utils.ats_scorer     import compute_ats_score, compute_jd_match
from utils.skill_extractor import (
    extract_skills, get_all_skills_flat,
    detect_missing_skills, get_career_recommendations, get_available_roles,
)
from utils.database  import init_db, save_analysis, get_all_analyses, get_stats, delete_analysis
from utils.charts    import (
    gauge_chart, score_breakdown_bar, skill_sunburst,
    skills_radar, jd_match_donut, career_match_bar, history_line,
)
import utils.gemini_helper as gemini
from utils.pdf_report import generate_pdf_report

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "AI Resume Analyzer — Built with Google Gemini Free API"},
)

init_db()# ── Custom CSS (Black background, white text, Calibri font) ───────────────────
st.markdown("""
<style>
/* Global - Calibri font */
html, body, [class*="css"] {
    font-family: Calibri, 'Calibri', 'Segoe UI', Arial, sans-serif !important;
}

/* Base application background */
.stApp {
    background-color: #000000 !important;
    min-height: 100vh;
}
.main .block-container { padding: 1.5rem 2rem !important; }

/* Set text colors globally but safely */
p, li, label, h1, h2, h3, h4, h5, h6, .stMarkdown, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
    color: #FFFFFF !important;
    font-family: Calibri, 'Calibri', 'Segoe UI', Arial, sans-serif !important;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #080808 !important;
    border-right: 1px solid #2A2A2A !important;
}
[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Sidebar Radio buttons */
[data-testid="stSidebar"] .stRadio label {
    color: #CCCCCC !important;
    font-size: 0.95rem !important;
}
[data-testid="stSidebar"] .stRadio [aria-checked="true"] + label {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Hero Header */
.hero-header {
    background: #0D0D0D;
    border: 1px solid #2A2A2A;
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    text-align: center;
}
.hero-title {
    font-size: 2.8rem !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    margin: 0 !important;
    letter-spacing: -1px;
}
.hero-subtitle {
    color: #999999 !important;
    font-size: 1.1rem;
    margin-top: 0.5rem;
}

/* Metric Cards */
.metric-card {
    background: #0D0D0D;
    border: 1px solid #2A2A2A;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    transition: border-color 0.2s, transform 0.2s;
}
.metric-card:hover {
    transform: translateY(-3px);
    border-color: #555555;
}
.metric-card .metric-value {
    font-size: 2.5rem;
    font-weight: 800;
    color: #FFFFFF;
}
.metric-card .metric-label {
    font-size: 0.85rem;
    color: #888888;
    margin-top: 0.25rem;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Section Cards */
.section-card {
    background: #0D0D0D;
    border: 1px solid #2A2A2A;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.section-card:hover { border-color: #555555; }
.section-card-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    border-bottom: 1px solid #2A2A2A;
    padding-bottom: 0.5rem;
}

/* Skill Tags */
.skill-tag {
    display: inline-block;
    background: #1A1A1A;
    border: 1px solid #3A3A3A;
    border-radius: 6px;
    padding: 4px 12px;
    font-size: 0.82rem;
    margin: 3px;
    color: #FFFFFF !important;
    font-weight: 500;
}
.skill-tag:hover { background: #2A2A2A; }
.skill-tag.missing {
    background: #1A0A0A;
    border-color: #5A2A2A;
    color: #FF6B6B !important;
}
.skill-tag.present {
    background: #0A1A0A;
    border-color: #2A5A2A;
    color: #6BFF6B !important;
}

/* Score Badge */
.score-badge {
    display: inline-block;
    padding: 6px 20px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 1rem;
}
.score-high { background: #0A1A0A; color: #4CAF50 !important; border: 1px solid #4CAF50; }
.score-mid  { background: #1A1200; color: #FF9800 !important; border: 1px solid #FF9800; }
.score-low  { background: #1A0A0A; color: #F44336 !important; border: 1px solid #F44336; }

/* Section Detected Indicator */
.section-detected { color: #4CAF50 !important; font-weight: 600; }
.section-missing  { color: #F44336 !important; font-weight: 600; }

/* Info / Warning / Success Boxes */
.info-box {
    background: #0D0D0D;
    border-left: 3px solid #555555;
    border-radius: 6px;
    padding: 0.9rem 1.2rem;
    margin: 0.6rem 0;
    font-size: 0.95rem;
    color: #FFFFFF !important;
}
.warning-box {
    background: #111100;
    border-left: 3px solid #FF9800;
    border-radius: 6px;
    padding: 0.9rem 1.2rem;
    margin: 0.6rem 0;
    color: #FFCC88 !important;
}
.success-box {
    background: #001100;
    border-left: 3px solid #4CAF50;
    border-radius: 6px;
    padding: 0.9rem 1.2rem;
    margin: 0.6rem 0;
    color: #88FF88 !important;
}

/* Upload Zone */
[data-testid="stFileUploader"] {
    background: #0D0D0D !important;
    border: 2px dashed #3A3A3A !important;
    border-radius: 12px !important;
    padding: 2rem !important;
}
[data-testid="stFileUploader"] * {
    color: #FFFFFF !important;
}

/* Buttons (Monochrome high contrast) */
.stButton > button {
    background-color: #FFFFFF !important;
    border: 1px solid #FFFFFF !important;
    border-radius: 8px !important;
    padding: 0.6rem 2rem !important;
    font-size: 0.95rem !important;
    transition: all 0.15s !important;
}
.stButton > button, .stButton > button * {
    color: #000000 !important;
    font-weight: 700 !important;
}
.stButton > button:hover {
    background-color: #E0E0E0 !important;
    border-color: #E0E0E0 !important;
}

/* Download button overrides */
.stDownloadButton > button {
    background-color: #1A1A1A !important;
    border: 1px solid #FFFFFF !important;
}
.stDownloadButton > button, .stDownloadButton > button * {
    color: #FFFFFF !important;
}
.stDownloadButton > button:hover {
    background-color: #333333 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #0D0D0D !important;
    border-radius: 8px !important;
    padding: 4px !important;
    gap: 4px !important;
    border: 1px solid #2A2A2A !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px !important;
    padding: 8px 20px !important;
}
.stTabs [data-baseweb="tab"], .stTabs [data-baseweb="tab"] * {
    color: #888888 !important;
}
.stTabs [aria-selected="true"] {
    background: #FFFFFF !important;
}
.stTabs [aria-selected="true"], .stTabs [aria-selected="true"] * {
    color: #000000 !important;
    font-weight: 700 !important;
}

/* Input fields */
.stTextInput input, .stTextArea textarea, [data-testid="stSelectbox"] div {
    background-color: #0D0D0D !important;
    border: 1px solid #3A3A3A !important;
    border-radius: 8px !important;
    color: #FFFFFF !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #FFFFFF !important;
}
.stTextInput label, .stTextArea label, .stSelectbox label {
    color: #CCCCCC !important;
}

/* Expander */
.streamlit-expanderHeader, .streamlit-expanderHeader * {
    background-color: #0D0D0D !important;
    color: #FFFFFF !important;
}

/* Divider */
hr { border-color: #2A2A2A !important; }

/* Alerts native */
[data-testid="stAlert"], [data-testid="stAlert"] * {
    background-color: #0D0D0D !important;
    color: #FFFFFF !important;
}

/* Selectbox dropdown options list styling */
div[role="listbox"], ul[role="listbox"] {
    background-color: #0D0D0D !important;
    border: 1px solid #3A3A3A !important;
}
div[role="option"], li[role="option"] {
    color: #FFFFFF !important;
}
div[role="option"]:hover, li[role="option"]:hover {
    background-color: #222222 !important;
}
</style>
""", unsafe_allow_html=True)
# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def ss(key, default=None):
    if key not in st.session_state:
        st.session_state[key] = default
    return st.session_state[key]


def clear_results():
    for k in ["parsed", "ats_result", "skills_by_cat", "all_skills",
              "jd_match", "summary", "suggestions", "interview_qs",
              "career_recs", "missing_info", "pdf_bytes"]:
        st.session_state.pop(k, None)


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0;'>
        <div style='font-family: Calibri, sans-serif; font-size:1.5rem; font-weight:800; color:#FFFFFF;'>
            AI Resume Analyzer
        </div>
        <div style='color:#888888; font-size:0.8rem; margin-top:4px;'>
            Powered by Google Gemini
        </div>
    </div>
    <hr style='border-color:#2A2A2A; margin:0.5rem 0 1rem;'>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["Home and Upload", "ATS Analysis", "Skills Analysis",
         "JD Matcher", "AI Insights", "History", "Settings"],
        label_visibility="collapsed",
    )

    st.markdown("<hr style='border-color:#2A2A2A; margin:1rem 0;'>", unsafe_allow_html=True)

    # ── API Key Setup in Sidebar ───
    # ── API Key Setup in Sidebar ───
    api_key_configured = False
    current_key = os.getenv("GEMINI_API_KEY", "")
    if current_key and current_key != "your_gemini_api_key_here":
        api_key_configured = True

    with st.expander("Gemini API Key", expanded=False):
        if api_key_configured:
            st.success("API Status: Configured")
            if st.button("Change / Remove Key"):
                # Clear key
                env_path = os.path.join(os.path.dirname(__file__), ".env")
                if os.path.exists(env_path):
                    with open(env_path, "w") as f:
                        f.write("GEMINI_API_KEY=\n")
                os.environ["GEMINI_API_KEY"] = ""
                gemini._model = None
                st.rerun()
        else:
            api_key_input = st.text_input(
                "Enter API Key",
                value="",
                type="password",
                help="Get your free key at https://aistudio.google.com/app/apikey",
            )
            if api_key_input:
                env_path = os.path.join(os.path.dirname(__file__), ".env")
                with open(env_path, "w") as f:
                    f.write(f"GEMINI_API_KEY={api_key_input}\n")
                os.environ["GEMINI_API_KEY"] = api_key_input
                gemini._model = None  # reset cached model
                st.success("API key configured!")
                st.rerun()
            st.markdown(
                "[Get Free API Key](https://aistudio.google.com/app/apikey)",
                unsafe_allow_html=False,
            )

    # Stats
    stats = get_stats()
    st.markdown(f"""
    <div style='background:#0D0D0D; border:1px solid #2A2A2A; border-radius:8px; padding:1rem; margin-top:1rem;'>
        <div style='color:#888888; font-size:0.75rem; text-transform:uppercase; letter-spacing:1px; margin-bottom:0.75rem;'>Session Stats</div>
        <div style='display:flex; justify-content:space-between; margin-bottom:0.5rem;'>
            <span style='color:#FFFFFF;'>Analyses Done</span>
            <span style='color:#FFFFFF; font-weight:700;'>{stats['total_analyses']}</span>
        </div>
        <div style='display:flex; justify-content:space-between; margin-bottom:0.5rem;'>
            <span style='color:#FFFFFF;'>Avg ATS Score</span>
            <span style='color:#FFFFFF; font-weight:700;'>{stats['avg_ats_score']}</span>
        </div>
        <div style='display:flex; justify-content:space-between;'>
            <span style='color:#FFFFFF;'>Best Score</span>
            <span style='color:#FFFFFF; font-weight:700;'>{stats['max_ats_score']}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# HOME & UPLOAD PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_home():
    # Hero
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">AI Resume Analyzer</div>
        <div class="hero-subtitle">
            Upload your resume, Get your ATS score, Beat the bots, Land your dream job
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Feature pills
    features = [
        ("PDF & DOCX"), ("ATS Score"), ("Section Detection"),
        ("AI Suggestions"), ("JD Matching"), ("Interview Prep"),
        ("Career Path"), ("PDF Report"),
    ]
    cols = st.columns(len(features))
    for col, label in zip(cols, features):
        col.markdown(f"""
        <div style='background:#0D0D0D; border:1px solid #2A2A2A; border-radius:8px;
                    padding:1rem 0.5rem; text-align:center;'>
            <div style='font-size:0.85rem; color:#FFFFFF; margin-top:4px;'>{label}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Upload + Config ───────────────────────────────────────────────────────
    col_up, col_cfg = st.columns([3, 2], gap="large")

    with col_up:
        st.markdown('<div class="section-card-title">Upload Your Resume</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Drag & drop your resume here",
            type=["pdf", "docx", "doc"],
            help="Supported formats: PDF, DOCX, DOC",
            label_visibility="collapsed",
        )

        if uploaded_file:
            st.markdown(f"""
            <div class="success-box">
                File {uploaded_file.name} uploaded successfully!
                ({round(uploaded_file.size / 1024, 1)} KB)
            </div>
            """, unsafe_allow_html=True)

    with col_cfg:
        st.markdown('<div class="section-card-title">Analysis Settings</div>', unsafe_allow_html=True)
        target_role = st.selectbox(
            "Target Role",
            ["Auto-detect"] + get_available_roles(),
            help="Select your target role for skill gap analysis",
        )
        jd_text = st.text_area(
            "Paste Job Description (optional)",
            placeholder="Paste the job description here for JD matching...",
            height=140,
        )

    # ── Analyse Button ────────────────────────────────────────────────────────
    if uploaded_file:
        if st.button("Analyse Resume", use_container_width=True):
            clear_results()
            run_analysis(uploaded_file, target_role, jd_text)


def run_analysis(uploaded_file, target_role: str, jd_text: str):
    """Full analysis pipeline with progress feedback."""
    progress = st.progress(0, text="Starting analysis...")
    status   = st.empty()

    try:
        # 1. Parse
        status.markdown("Extracting text from resume...")
        ext = uploaded_file.name.rsplit(".", 1)[-1].lower()
        parsed = parse_resume(uploaded_file, ext)
        st.session_state["parsed"] = parsed
        progress.progress(15, text="Text extracted")

        if len(parsed["raw_text"]) < 50:
            st.error("Could not extract enough text from this file. Try a different format.")
            return

        # 2. Skills
        status.markdown("Extracting skills...")
        skills_by_cat = extract_skills(parsed["raw_text"])
        all_skills    = get_all_skills_flat(skills_by_cat)
        st.session_state["skills_by_cat"] = skills_by_cat
        st.session_state["all_skills"]    = all_skills
        progress.progress(30, text="Skills extracted")

        # 3. ATS Score
        status.markdown("Computing ATS score...")
        ats_result = compute_ats_score(parsed, all_skills)
        st.session_state["ats_result"] = ats_result
        progress.progress(45, text="ATS score computed")

        # 4. JD Match
        if jd_text.strip():
            status.markdown("Matching against job description...")
            jd_match = compute_jd_match(parsed["raw_text"], jd_text)
            st.session_state["jd_match"] = jd_match
            st.session_state["jd_text"]  = jd_text
        progress.progress(55, text="JD match done")

        # 5. Career recs
        status.markdown("Generating career recommendations...")
        career_recs = get_career_recommendations(skills_by_cat)
        st.session_state["career_recs"] = career_recs
        role = target_role if target_role != "Auto-detect" else (
            career_recs[0]["role"] if career_recs else "Full Stack Developer"
        )
        st.session_state["target_role"] = role
        missing_info = detect_missing_skills(all_skills, role)
        st.session_state["missing_info"] = missing_info
        progress.progress(65, text="Career recs done")

        # 6. Save to DB
        jd_sim = st.session_state.get("jd_match", {}).get("similarity", 0.0)
        save_analysis(
            parsed["name"], parsed["email"], uploaded_file.name,
            ats_result["total_score"], all_skills,
            parsed["sections_present"], jd_sim, role,
        )
        progress.progress(75, text="Saved to history")

        # 7. Gemini AI (best-effort)
        status.markdown("Generating AI insights...")
        api_key = os.getenv("GEMINI_API_KEY", "")
        if api_key and api_key != "your_gemini_api_key_here":
            try:
                summary = gemini.generate_resume_summary(parsed["raw_text"], parsed["name"])
                st.session_state["summary"] = summary
                progress.progress(82, text="Summary generated")

                suggestions = gemini.generate_improvement_suggestions(
                    parsed["raw_text"], ats_result["total_score"], ats_result["tips"]
                )
                st.session_state["suggestions"] = suggestions
                progress.progress(90, text="Suggestions generated")

                interview_qs = gemini.generate_interview_questions(
                    parsed["raw_text"], st.session_state.get("target_role", "")
                )
                st.session_state["interview_qs"] = interview_qs
            except Exception as e:
                st.session_state["summary"] = ""
                st.warning(f"AI features unavailable: {e}")
        else:
            st.session_state["summary"] = ""
            st.info("Add your Gemini API key in the sidebar for AI-powered insights.")

        progress.progress(100, text="Analysis complete!")
        time.sleep(0.5)
        progress.empty()
        status.empty()

        st.markdown("""
        <div class="success-box" style='font-size:1.1rem; font-weight:600;'>
            Analysis complete! Use the sidebar to explore your results.
        </div>
        """, unsafe_allow_html=True)

    except Exception as e:
        progress.empty()
        status.empty()
        st.error(f"Analysis failed: {str(e)}")
        st.exception(e)


# ═══════════════════════════════════════════════════════════════════════════════
# ATS ANALYSIS PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_ats():
    st.markdown('<h2 style="color:#FFFFFF; font-family:Calibri;">ATS Score Analysis</h2>',
                unsafe_allow_html=True)

    if "ats_result" not in st.session_state:
        st.markdown('<div class="warning-box">No analysis data yet. Please upload and analyse your resume first.</div>',
                    unsafe_allow_html=True)
        return

    ats    = st.session_state["ats_result"]
    parsed = st.session_state["parsed"]
    score  = ats["total_score"]

    # ── Top metric row ─────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    score_class = "score-high" if score >= 75 else "score-mid" if score >= 50 else "score-low"
    score_label = 'Excellent' if score>=75 else 'Good' if score>=50 else 'Needs Work'

    c1.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#FFFFFF">
            {score}
        </div>
        <div class="metric-label">ATS Score / 100</div>
        <div style="margin-top:8px;">
            <span class="score-badge {score_class}">{score_label}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    c2.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#FFFFFF;">{parsed['word_count']}</div>
        <div class="metric-label">Word Count</div>
    </div>
    """, unsafe_allow_html=True)

    sections = parsed.get("sections_present", {})
    found_sections = sum(1 for v in sections.values() if v)
    c3.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#FFFFFF;">{found_sections}</div>
        <div class="metric-label">Sections Found</div>
    </div>
    """, unsafe_allow_html=True)

    skills_count = len(st.session_state.get("all_skills", []))
    c4.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#FFFFFF;">{skills_count}</div>
        <div class="metric-label">Skills Detected</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts Row ─────────────────────────────────────────────────────────────
    col_gauge, col_bar = st.columns([1, 2])
    with col_gauge:
        st.plotly_chart(gauge_chart(score), use_container_width=True)
    with col_bar:
        st.plotly_chart(score_breakdown_bar(ats["breakdown"]), use_container_width=True)

    # ── Score progress bars ────────────────────────────────────────────────────
    st.markdown('<div class="section-card-title">Category Scores</div>', unsafe_allow_html=True)
    max_weights = {
        "Contact Info": 10, "Sections Present": 20, "Power Keywords": 15,
        "Resume Length": 10, "Skill Count": 15, "Quantified Impact": 15,
        "Format Quality": 5,  "Education": 5,  "Projects": 5,
    }
    for cat, s in ats["breakdown"].items():
        mx = max_weights.get(cat, 10)
        pct = int((s / mx) * 100)
        col_l, col_r = st.columns([4, 1])
        col_l.markdown(f"**{cat}**")
        col_r.markdown(f"**{s}/{mx}**")
        st.progress(pct / 100)

    # ── Candidate Info ─────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_info, col_secs = st.columns(2)

    with col_info:
        st.markdown('<div class="section-card-title">Extracted Info</div>', unsafe_allow_html=True)
        info_items = [
            ("Name",     parsed.get("name", "N/A")),
            ("Email",    parsed.get("email", "N/A") or "Not found"),
            ("Phone",    parsed.get("phone", "N/A") or "Not found"),
            ("LinkedIn", parsed.get("linkedin") or "Not found"),
            ("GitHub",   parsed.get("github") or "Not found"),
        ]
        for label, val in info_items:
            st.markdown(f"**{label}:** {val}")

    with col_secs:
        st.markdown('<div class="section-card-title">Resume Sections</div>', unsafe_allow_html=True)
        for sec, present in sections.items():
            status_text = "Present" if present else "Missing"
            cls  = "section-detected" if present else "section-missing"
            st.markdown(f'<span class="{cls}">{sec.title()}: {status_text}</span>',
                        unsafe_allow_html=True)

    # ── ATS Tips ───────────────────────────────────────────────────────────────
    tips = ats.get("tips", [])
    if tips:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-card-title">Quick Fixes</div>', unsafe_allow_html=True)
        for tip in tips:
            st.markdown(f"""
            <div class="info-box">{tip}</div>
            """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SKILLS ANALYSIS PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_skills():
    st.markdown('<h2 style="color:#FFFFFF; font-family:Calibri;">Skills Analysis</h2>',
                unsafe_allow_html=True)

    if "skills_by_cat" not in st.session_state:
        st.markdown('<div class="warning-box">Please upload and analyse your resume first.</div>',
                    unsafe_allow_html=True)
        return

    skills_by_cat = st.session_state["skills_by_cat"]
    all_skills    = st.session_state["all_skills"]
    missing_info  = st.session_state.get("missing_info", {})
    target_role   = st.session_state.get("target_role", "")
    career_recs   = st.session_state.get("career_recs", [])

    # ── Sunburst ───────────────────────────────────────────────────────────────
    col_sun, col_radar = st.columns([1, 1])
    with col_sun:
        if skills_by_cat:
            st.plotly_chart(skill_sunburst(skills_by_cat), use_container_width=True)
        else:
            st.info("No skills detected in the resume.")

    with col_radar:
        if missing_info and target_role:
            fig = skills_radar(
                missing_info.get("present", []),
                missing_info.get("required", []),
                target_role,
            )
            if fig.data:
                st.plotly_chart(fig, use_container_width=True)

    # ── Skills by category ─────────────────────────────────────────────────────
    st.markdown('<div class="section-card-title">Detected Skills by Category</div>',
                unsafe_allow_html=True)
    if not skills_by_cat:
        st.warning("No skills were detected. Make sure your resume has a Skills section.")
    else:
        for cat, skills in skills_by_cat.items():
            with st.expander(f"**{cat}** — {len(skills)} skills", expanded=True):
                tags = " ".join(f'<span class="skill-tag">{s.title()}</span>' for s in skills)
                st.markdown(tags, unsafe_allow_html=True)

    # ── Missing Skills ─────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="section-card-title">Skill Gap — {target_role}</div>',
                unsafe_allow_html=True)

    if missing_info:
        match_pct = missing_info.get("match_percentage", 0)
        col_m1, col_m2 = st.columns([3, 1])
        col_m1.progress(match_pct / 100, text=f"Role match: {match_pct}%")
        col_m2.markdown(f"**{match_pct}% match**")

        col_p, col_m = st.columns(2)
        with col_p:
            st.markdown("**Skills You Have:**")
            tags = " ".join(
                f'<span class="skill-tag present">{s.title()}</span>'
                for s in missing_info.get("present", [])
            )
            st.markdown(tags or "None matched", unsafe_allow_html=True)

        with col_m:
            st.markdown("**Skills to Learn:**")
            tags = " ".join(
                f'<span class="skill-tag missing">{s.title()}</span>'
                for s in missing_info.get("missing", [])
            )
            st.markdown(tags or "None missing! You are fully matched.", unsafe_allow_html=True)

    # ── Career Match Chart ─────────────────────────────────────────────────────
    if career_recs:
        st.markdown("<br>", unsafe_allow_html=True)
        st.plotly_chart(career_match_bar(career_recs), use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# JD MATCHER PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_jd():
    st.markdown('<h2 style="color:#FFFFFF; font-family:Calibri;">Job Description Matcher</h2>',
                unsafe_allow_html=True)

    if "parsed" not in st.session_state:
        st.markdown('<div class="warning-box">Please upload and analyse your resume first.</div>',
                    unsafe_allow_html=True)
        return

    # If JD was provided during upload, show existing results
    existing_jd = st.session_state.get("jd_match")
    existing_jd_text = st.session_state.get("jd_text", "")

    jd_input = st.text_area(
        "Paste Job Description",
        value=existing_jd_text,
        placeholder="Paste the full job description here...",
        height=220,
    )

    if st.button("Match Against Resume", use_container_width=True):
        if not jd_input.strip():
            st.warning("Please paste a job description first.")
        else:
            with st.spinner("Analysing match..."):
                jd_match = compute_jd_match(
                    st.session_state["parsed"]["raw_text"], jd_input
                )
                st.session_state["jd_match"]  = jd_match
                st.session_state["jd_text"]   = jd_input

    jd_match = st.session_state.get("jd_match")
    if not jd_match or jd_match.get("similarity", 0) == 0:
        st.info("Paste a job description above and click Match to see results.")
        return

    sim = jd_match["similarity"]

    # ── Match donut + stats ────────────────────────────────────────────────────
    col_donut, col_kw = st.columns([1, 2])
    with col_donut:
        st.plotly_chart(jd_match_donut(sim), use_container_width=True)

    with col_kw:
        st.markdown(f"""
        <div style='padding:1rem;'>
            <div style='font-size:1rem; color:#888888; margin-bottom:1rem;'>
                Match Status: { 'Strong Match' if sim>=60 else 'Moderate Match' if sim>=35 else 'Weak Match' }
                - Your resume matches {sim}% of the job description.
            </div>
        </div>
        """, unsafe_allow_html=True)

        matching = jd_match.get("matching_keywords", [])
        missing  = jd_match.get("missing_keywords",  [])

        if matching:
            st.markdown("**Matching Keywords:**")
            tags = " ".join(f'<span class="skill-tag present">{w}</span>' for w in matching[:20])
            st.markdown(tags, unsafe_allow_html=True)

        if missing:
            st.markdown("<br>**Missing Keywords:**", unsafe_allow_html=True)
            tags = " ".join(f'<span class="skill-tag missing">{w}</span>' for w in missing[:20])
            st.markdown(tags, unsafe_allow_html=True)

    # ── AI JD Insights ─────────────────────────────────────────────────────────
    api_key = os.getenv("GEMINI_API_KEY", "")
    if api_key and api_key != "your_gemini_api_key_here":
        if st.button("Get AI Tailoring Suggestions"):
            with st.spinner("Generating tailoring suggestions..."):
                insights = gemini.generate_jd_insights(
                    st.session_state["parsed"]["raw_text"],
                    jd_input,
                    sim,
                    missing,
                )
                st.markdown('<div class="section-card-title">AI Tailoring Suggestions</div>',
                            unsafe_allow_html=True)
                st.markdown(insights)
    else:
        st.info("Add your Gemini API key in the sidebar to get AI tailoring suggestions.")


# ═══════════════════════════════════════════════════════════════════════════════
# AI INSIGHTS PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_ai():
    st.markdown('<h2 style="color:#FFFFFF; font-family:Calibri;">AI-Powered Insights</h2>',
                unsafe_allow_html=True)

    if "parsed" not in st.session_state:
        st.markdown('<div class="warning-box">Please upload and analyse your resume first.</div>',
                    unsafe_allow_html=True)
        return

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key or api_key == "your_gemini_api_key_here":
        st.markdown("""
        <div class="warning-box">
            Gemini API Key Required<br>
            Add your free API key in the sidebar to unlock AI features.<br>
            <a href="https://aistudio.google.com/app/apikey" target="_blank" style="color:#FFFFFF; text-decoration: underline;">
                Get your free API key here
            </a>
        </div>
        """, unsafe_allow_html=True)

    tabs = st.tabs(["Resume Summary", "Improvements", "Interview Questions", "Career Advice"])

    # Tab 1 — Summary
    with tabs[0]:
        summary = st.session_state.get("summary", "")
        if summary:
            st.markdown(f"""
            <div class="section-card">
                <div class="section-card-title">AI-Generated Resume Summary</div>
                <p style="line-height:1.8; font-size:1.05rem;">{summary}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            if st.button("Generate Resume Summary"):
                with st.spinner("Gemini is reading your resume..."):
                    summary = gemini.generate_resume_summary(
                        st.session_state["parsed"]["raw_text"],
                        st.session_state["parsed"]["name"],
                    )
                    st.session_state["summary"] = summary
                st.rerun()

    # Tab 2 — Suggestions
    with tabs[1]:
        suggestions = st.session_state.get("suggestions", "")
        if suggestions:
            st.markdown('<div class="section-card-title">AI Improvement Suggestions</div>',
                        unsafe_allow_html=True)
            for line in suggestions.split("\n"):
                if line.strip():
                    st.markdown(f'<div class="info-box">{line}</div>', unsafe_allow_html=True)
        else:
            if st.button("Generate Improvement Suggestions"):
                ats = st.session_state.get("ats_result", {})
                with st.spinner("Generating suggestions..."):
                    suggestions = gemini.generate_improvement_suggestions(
                        st.session_state["parsed"]["raw_text"],
                        ats.get("total_score", 0),
                        ats.get("tips", []),
                    )
                    st.session_state["suggestions"] = suggestions
                st.rerun()

    # Tab 3 — Interview Questions
    with tabs[2]:
        iq = st.session_state.get("interview_qs", {})
        if iq and not iq.get("error"):
            q_map = {
                "hr": ("HR / Behavioral Questions", "#FFFFFF"),
                "technical": ("Technical Questions", "#E0E0E0"),
                "project": ("Project-Based Questions", "#CCCCCC"),
            }
            for key, (title, color) in q_map.items():
                questions = iq.get(key, [])
                if questions:
                    st.markdown(f'<div class="section-card-title" style="color:{color}">{title}</div>',
                                unsafe_allow_html=True)
                    for i, q in enumerate(questions, 1):
                        with st.expander(f"Question {i}: {q[:80]}..." if len(q) > 80 else f"Question {i}: {q}"):
                            st.markdown(f"**{q}**")
                            st.caption("Think through this question using the STAR method (Situation, Task, Action, Result)")
        else:
            role = st.session_state.get("target_role", "")
            if st.button("Generate Interview Questions"):
                with st.spinner("Generating interview questions..."):
                    iq = gemini.generate_interview_questions(
                        st.session_state["parsed"]["raw_text"], role
                    )
                    st.session_state["interview_qs"] = iq
                st.rerun()

    # Tab 4 — Career Advice
    with tabs[3]:
        career_recs = st.session_state.get("career_recs", [])
        missing_info = st.session_state.get("missing_info", {})
        top_roles = [r["role"] for r in career_recs[:3]]
        missing_skills = missing_info.get("missing", [])

        if st.button("Generate Personalised Career Advice"):
            with st.spinner("Crafting your career roadmap..."):
                advice = gemini.generate_career_advice(
                    st.session_state["parsed"]["raw_text"],
                    top_roles,
                    missing_skills,
                )
                st.session_state["career_advice"] = advice
            st.rerun()

        advice = st.session_state.get("career_advice", "")
        if advice:
            st.markdown(advice)

        # Show top career matches
        if career_recs:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-card-title">Top 5 Career Matches</div>',
                        unsafe_allow_html=True)
            for rec in career_recs[:5]:
                col_r, col_p = st.columns([3, 1])
                col_r.markdown(f"**{rec['role']}**")
                col_p.markdown(f"**{rec['match_percentage']}%**")
                st.progress(rec["match_percentage"] / 100)

    # ── PDF Download ───────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### Download Full Report")

    if st.button("Generate PDF Report", use_container_width=True):
        with st.spinner("Building your PDF report..."):
            try:
                pdf_bytes = generate_pdf_report(
                    parsed     = st.session_state.get("parsed", {}),
                    ats_result = st.session_state.get("ats_result", {"total_score": 0, "breakdown": {}, "tips": []}),
                    skills_by_category = st.session_state.get("skills_by_cat", {}),
                    jd_match   = st.session_state.get("jd_match"),
                    summary    = st.session_state.get("summary", ""),
                    suggestions = st.session_state.get("suggestions", ""),
                    interview_qs = st.session_state.get("interview_qs", {}),
                    target_role  = st.session_state.get("target_role", ""),
                )
                st.session_state["pdf_bytes"] = pdf_bytes
            except Exception as e:
                st.error(f"PDF generation error: {e}")

    pdf_bytes = st.session_state.get("pdf_bytes")
    if pdf_bytes:
        name = st.session_state.get("parsed", {}).get("name", "Candidate").replace(" ", "_")
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name=f"AI_Resume_Report_{name}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# HISTORY PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_history():
    st.markdown('<h2 style="color:#FFFFFF; font-family:Calibri;">Analysis History</h2>',
                unsafe_allow_html=True)

    analyses = get_all_analyses()
    if not analyses:
        st.info("No analyses yet. Upload your first resume to get started!")
        return

    # ── Timeline Chart ─────────────────────────────────────────────────────────
    chart = history_line(analyses)
    if chart:
        st.plotly_chart(chart, use_container_width=True)

    # ── Stats Row ─────────────────────────────────────────────────────────────
    stats = get_stats()
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Analyses", stats["total_analyses"])
    c2.metric("Average ATS Score", f"{stats['avg_ats_score']}/100")
    c3.metric("Best Score", f"{stats['max_ats_score']}/100")

    # ── Table ─────────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    for a in analyses:
        score = a["ats_score"]
        score_color = "#FFFFFF"
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 2, 1])
        col1.markdown(f"**{a['name'] or 'Unknown'}**  \n`{a['filename']}`")
        col2.markdown(f"Email: {a['email'] or '-'}")
        col3.markdown(f"<span style='color:{score_color}; font-weight:700; font-size:1.2rem;'>{score}</span>",
                      unsafe_allow_html=True)
        col4.markdown(f"Date: {a['created_at'][:10]}")
        if col5.button("Delete", key=f"del_{a['id']}", help="Delete this record"):
            delete_analysis(a["id"])
            st.rerun()
        st.markdown("<hr style='border-color:#2A2A2A; margin:4px 0;'>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SETTINGS PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def page_settings():
    st.markdown('<h2 style="color:#FFFFFF; font-family:Calibri;">Settings & Help</h2>',
                unsafe_allow_html=True)

    tabs = st.tabs(["API Setup", "How to Use", "About"])

    with tabs[0]:
        st.markdown("### Configure Google Gemini API Key")
        st.markdown("""
        <div class="info-box">
            The AI features use Google Gemini's free tier — no credit card required!<br>
            You get free requests on the Gemini models.
        </div>
        """, unsafe_allow_html=True)

        api_key_configured = False
        current_key = os.getenv("GEMINI_API_KEY", "")
        if current_key and current_key != "your_gemini_api_key_here":
            api_key_configured = True

        if api_key_configured:
            st.success("Google Gemini API Key is configured and running silently.")
            if st.button("Reset / Delete Key"):
                env_path = os.path.join(os.path.dirname(__file__), ".env")
                if os.path.exists(env_path):
                    with open(env_path, "w") as f:
                        f.write("GEMINI_API_KEY=\n")
                os.environ["GEMINI_API_KEY"] = ""
                gemini._model = None
                st.success("API key deleted!")
                st.rerun()
        else:
            col1, col2 = st.columns([2, 1])
            with col1:
                key_val = st.text_input(
                    "Gemini API Key",
                    value="",
                    type="password",
                    placeholder="Enter your API key...",
                )
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Save Key"):
                    if key_val:
                        # Write to .env file
                        env_path = os.path.join(os.path.dirname(__file__), ".env")
                        with open(env_path, "w") as f:
                            f.write(f"GEMINI_API_KEY={key_val}\n")
                        os.environ["GEMINI_API_KEY"] = key_val
                        gemini._model = None
                        st.success("API key saved to .env file!")
                        st.rerun()
                    else:
                        st.warning("Please enter a key first.")

        st.markdown("""
        **Steps to get your free Gemini API key:**
        1. Visit Google AI Studio
        2. Sign in with your Google account
        3. Click "Create API Key"
        4. Copy the key and paste it above
        """)

    with tabs[1]:
        st.markdown("""
        ### How to Use This Tool

        **Step 1 — Upload Resume**
        - Go to Home and Upload from the sidebar
        - Upload your PDF or DOCX resume
        - Optionally paste a job description for matching
        - Select your target role

        **Step 2 — Analyse**
        - Click Analyse Resume button
        - Wait for the analysis to complete

        **Step 3 — Explore Results**
        - ATS Analysis — See your ATS score breakdown
        - Skills Analysis — View detected skills and gaps
        - JD Matcher — Match against job descriptions
        - AI Insights — Get AI-powered suggestions, interview questions
        - History — Track your progress over time

        **Step 4 — Download Report**
        - Go to AI Insights and click Generate PDF Report
        - Download your professional PDF analysis report
        """)

    with tabs[2]:
        st.markdown("""
        ### About This Project

        **AI Resume Analyzer & ATS Score Checker** is a 100% free, open-source tool
        that helps job seekers optimise their resumes for Applicant Tracking Systems (ATS).

        **Tech Stack:**
        - Python + Streamlit (Frontend & Backend)
        - Google Gemini (Free AI API)
        - SQLite (Local Database)
        - Plotly (Interactive Charts)
        - pdfplumber + python-docx (Resume Parsing)
        - ReportLab (PDF Generation)
        - scikit-learn + NLTK (Text Analysis)

        **Totally Free:** No paid APIs, no subscriptions, no hidden costs.
        Runs 100% on your local machine.

        ---
        Built for students, freshers, and professionals.
        """)


# ═══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ═══════════════════════════════════════════════════════════════════════════════

page_map = {
    "Home and Upload":   page_home,
    "ATS Analysis":    page_ats,
    "Skills Analysis": page_skills,
    "JD Matcher":      page_jd,
    "AI Insights":     page_ai,
    "History":         page_history,
    "Settings":        page_settings,
}

page_map[page]()
