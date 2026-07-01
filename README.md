# 🎯 AI Resume Analyzer & ATS Score Checker

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?logo=streamlit)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Google_Gemini-Free_API-green?logo=google)](https://aistudio.google.com)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

> **100% Free · No Paid APIs · Runs Locally · Production Ready**

A powerful AI-driven resume analyzer that gives you an ATS score, detects skills, matches job descriptions, generates interview questions, and creates downloadable PDF reports — all powered by Google Gemini's **free** API.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **Resume Upload** | PDF and DOCX support |
| 📊 **ATS Score (0-100)** | 9-category scoring with breakdown |
| 🔍 **Section Detection** | Education, Skills, Experience, Projects, Certifications |
| 💼 **Skill Extraction** | 200+ skills across 10 categories |
| ❌ **Missing Skills** | Gap analysis for your target role |
| 🤖 **AI Resume Summary** | Google Gemini-powered summary |
| ✨ **AI Improvements** | Actionable AI suggestions |
| 🎯 **JD Matching** | Cosine similarity + keyword analysis |
| 🎤 **Interview Questions** | HR, Technical, and Project-based |
| 📈 **Career Recommendations** | Best-fit role ranking |
| 📊 **Interactive Dashboard** | Gauge, radar, sunburst, and bar charts |
| 📑 **PDF Report** | Downloadable professional report |
| 🗄️ **History** | SQLite-backed analysis history |

---

## 🚀 Quick Start

### 1. Clone / Download

```bash
git clone https://github.com/yourusername/ai-resume-analyzer.git
cd ai-resume-analyzer
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get Your Free Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key

### 4. Configure API Key

Option A — Edit `.env` file:
```
GEMINI_API_KEY=your_api_key_here
```

Option B — Enter in the app sidebar under 🔑 **Gemini API Key**

### 5. Run the App

```bash
streamlit run app.py
```

Open your browser to **http://localhost:8501** 🎉

---

## 📁 Project Structure

```
ai-resume-analyzer/
│
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── .env                      # API key (not committed)
├── .env.example              # Template for .env
├── README.md                 # This file
│
├── utils/
│   ├── __init__.py
│   ├── resume_parser.py      # PDF/DOCX text extraction
│   ├── ats_scorer.py         # ATS scoring + JD matching
│   ├── skill_extractor.py    # 200+ skill detection
│   ├── gemini_helper.py      # Google Gemini AI calls
│   ├── database.py           # SQLite history
│   ├── charts.py             # Plotly visualisations
│   └── pdf_report.py         # PDF report generation
│
├── data/
│   └── resume_analyzer.db    # Auto-created SQLite DB
│
└── .streamlit/
    └── config.toml           # Dark theme configuration
```

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Streamlit + Custom CSS |
| **AI Engine** | Google Gemini 1.5 Flash (Free) |
| **NLP** | scikit-learn TF-IDF, NLTK |
| **PDF Parsing** | pdfplumber |
| **DOCX Parsing** | python-docx |
| **Charts** | Plotly |
| **Database** | SQLite (via Python sqlite3) |
| **PDF Export** | ReportLab |
| **Data** | pandas, numpy |

---

## 🌐 Free Deployment Guide

### Option 1 — Streamlit Community Cloud (Recommended, 100% Free)

1. Push your project to a GitHub repository
2. Visit [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub
4. Click **"New app"** → Select your repo → Set main file: `app.py`
5. Add your secret: `GEMINI_API_KEY = "your_key_here"` in **Secrets** settings
6. Click **Deploy** — your app gets a public URL!

### Option 2 — Railway (Free Tier)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

Add `GEMINI_API_KEY` in Railway's environment variables.

### Option 3 — Render (Free Tier)

1. Push to GitHub
2. Create a new **Web Service** on [render.com](https://render.com)
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5. Add environment variable: `GEMINI_API_KEY`

---

## 📤 GitHub Upload Guide

```bash
# Initialize git
git init

# Add all files (excluding secrets)
echo ".env" >> .gitignore
echo "data/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

git add .
git commit -m "🎯 Initial commit — AI Resume Analyzer"

# Create repo on GitHub, then:
git remote add origin https://github.com/yourusername/ai-resume-analyzer.git
git branch -M main
git push -u origin main
```

---

## 🔒 Privacy & Security

- ✅ All processing happens **locally** on your machine
- ✅ Resume text is only sent to Google Gemini for AI features (optional)
- ✅ No data is stored on any remote server
- ✅ SQLite database is local only
- ✅ API key is stored in `.env` (never committed to git)

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first.

---

## 📜 License

MIT License — Free for personal and commercial use.

---

## 🌟 Show Your Support

If this project helped you land a job or internship, please ⭐ star the repository!

---

*Built with ❤️ using Google Gemini Free API — 100% free for everyone.*
