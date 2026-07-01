"""
gemini_helper.py
Location: utils/gemini_helper.py
Purpose: All Google Gemini API calls – summary, suggestions, interview questions, career advice.
         Uses the new google-genai SDK (google.genai).
"""

import os
from dotenv import load_dotenv

load_dotenv()

_client = None
# Ordered fallback chain — first working model is used
_MODEL_FALLBACK = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-flash-latest",
]
_active_model = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key or api_key == "your_gemini_api_key_here":
            raise ValueError(
                "Gemini API key not configured. "
                "Please add GEMINI_API_KEY to your .env file. "
                "Get a free key at https://aistudio.google.com/app/apikey"
            )
        from google import genai
        _client = genai.Client(api_key=api_key)
    return _client


def _get_working_model(client) -> str:
    """Try each model in the fallback chain; return the first one that responds."""
    global _active_model
    if _active_model:
        return _active_model
    for model in _MODEL_FALLBACK:
        try:
            client.models.generate_content(model=model, contents="hi")
            _active_model = model
            return model
        except Exception as e:
            err = str(e)
            # 404 = model not found → try next
            # 429 = quota exhausted → try next
            if "404" in err or "429" in err:
                continue
            # Other errors — still try next but note it
            continue
    # If all failed (all quota exhausted), use first as default and let caller handle 429
    _active_model = _MODEL_FALLBACK[0]
    return _active_model


def _safe_generate(prompt: str, fallback: str = "") -> str:
    """Generate content with smart model fallback chain."""
    global _active_model
    try:
        client = _get_client()
        model = _get_working_model(client)
        response = client.models.generate_content(model=model, contents=prompt)
        return response.text.strip()
    except ValueError as e:
        return f"API Key Error: {str(e)}"
    except Exception as e:
        err = str(e)
        # If the active model hit quota, reset and try the next one
        if "429" in err or "RESOURCE_EXHAUSTED" in err:
            _active_model = None  # force re-probe on next call
            # Try each model once more
            try:
                client = _get_client()
                for model in _MODEL_FALLBACK:
                    try:
                        response = client.models.generate_content(model=model, contents=prompt)
                        _active_model = model
                        return response.text.strip()
                    except Exception:
                        continue
                return "AI features temporarily unavailable (daily quota reached). Please try again tomorrow or use a different API key."
            except Exception:
                pass
        return f"Generation Error: {str(e)}"


def generate_resume_summary(resume_text: str, name: str = "") -> str:
    prompt = f"""
You are an expert career coach. Based on the following resume text, write a professional 
3-4 sentence summary that highlights the candidate's key strengths, skills, and career goals.
Be concise, impactful, and ATS-friendly.

Candidate Name: {name or 'Not specified'}

Resume Text:
{resume_text[:3000]}

Write ONLY the summary paragraph. No headers, no bullet points.
"""
    return _safe_generate(prompt)


def generate_improvement_suggestions(resume_text: str, ats_score: int, tips: list) -> str:
    tips_str = "\n".join(f"- {t}" for t in tips) if tips else "No specific tips."
    prompt = f"""
You are an expert ATS resume consultant. The resume below has an ATS score of {ats_score}/100.

Current issues identified:
{tips_str}

Resume Text:
{resume_text[:3000]}

Provide 8-10 specific, actionable improvement suggestions to boost this resume's ATS score
and make it stand out to recruiters. Format as a numbered list. Be specific, practical, and direct.
Focus on content improvements, not just formatting advice.
"""
    return _safe_generate(prompt)


def generate_interview_questions(resume_text: str, target_role: str = "") -> dict:
    role_context = f"for a {target_role} role" if target_role else ""
    prompt = f"""
You are an expert technical interviewer. Based on this resume, generate interview questions {role_context}.

Resume Text:
{resume_text[:2500]}

Generate exactly:
- 5 HR/Behavioral questions (focus on soft skills, teamwork, challenges)
- 5 Technical questions (based on their listed skills and technologies)
- 5 Project-based questions (based on their projects and work experience)

Format your response EXACTLY like this:
HR_QUESTIONS:
1. [question]
2. [question]
3. [question]
4. [question]
5. [question]

TECHNICAL_QUESTIONS:
1. [question]
2. [question]
3. [question]
4. [question]
5. [question]

PROJECT_QUESTIONS:
1. [question]
2. [question]
3. [question]
4. [question]
5. [question]
"""
    raw = _safe_generate(prompt)
    return _parse_interview_questions(raw)


def _parse_interview_questions(raw: str) -> dict:
    sections = {"hr": [], "technical": [], "project": []}
    if "Error:" in raw:
        sections["error"] = raw
        return sections

    current = None
    for line in raw.split("\n"):
        stripped = line.strip()
        if "HR_QUESTIONS" in stripped.upper():
            current = "hr"
        elif "TECHNICAL_QUESTIONS" in stripped.upper():
            current = "technical"
        elif "PROJECT_QUESTIONS" in stripped.upper():
            current = "project"
        elif stripped and current and stripped[0].isdigit():
            # Remove leading number and dot
            q = stripped.split(".", 1)[-1].strip()
            if q:
                sections[current].append(q)
    return sections


def generate_career_advice(resume_text: str, top_roles: list, missing_skills: list) -> str:
    roles_str = ", ".join(top_roles[:3])
    missing_str = ", ".join(missing_skills[:10]) if missing_skills else "None identified"
    prompt = f"""
You are a senior career counselor specializing in tech careers.

Based on this resume:
{resume_text[:2000]}

Top matching roles: {roles_str}
Missing skills for top roles: {missing_str}

Provide:
1. A brief career path recommendation (2-3 sentences)
2. Top 3 skills to learn next (with free resources)
3. Two actionable steps to take in the next 30 days
4. One specific project idea to build to strengthen the profile

Be encouraging, specific, and practical. Format with clear sections using emoji headers.
"""
    return _safe_generate(prompt)


def generate_jd_insights(resume_text: str, jd_text: str, similarity: float, missing_kw: list) -> str:
    missing_str = ", ".join(missing_kw[:15]) if missing_kw else "None"
    prompt = f"""
You are an expert resume tailoring consultant.

Job Description:
{jd_text[:1500]}

Resume:
{resume_text[:1500]}

Current match score: {similarity}%
Missing keywords: {missing_str}

Provide 5 specific suggestions to tailor this resume for this job description.
Focus on which sections to update, what keywords to add, and how to rephrase experience
to better match the JD. Be direct and actionable. Format as a numbered list.
"""
    return _safe_generate(prompt)
