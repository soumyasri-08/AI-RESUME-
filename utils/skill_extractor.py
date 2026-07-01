"""
skill_extractor.py
Location: utils/skill_extractor.py
Purpose: Extract technical and soft skills from resume text and detect missing ones.
"""

import re

# ─── Master Skills Database ──────────────────────────────────────────────────

SKILLS_DB = {
    "Programming Languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#", "go", "golang",
        "rust", "kotlin", "swift", "r", "scala", "php", "ruby", "perl", "matlab",
        "dart", "bash", "shell", "powershell", "vba", "assembly",
    ],
    "Web Development": [
        "html", "css", "react", "reactjs", "react.js", "angular", "angularjs", "vue",
        "vuejs", "next.js", "nextjs", "nuxt", "svelte", "bootstrap", "tailwind",
        "jquery", "node", "nodejs", "express", "fastapi", "flask", "django",
        "spring boot", "spring", "asp.net", "laravel", "graphql", "rest api",
        "restful", "websocket", "redux", "webpack", "vite",
    ],
    "Data Science & ML": [
        "machine learning", "deep learning", "neural network", "natural language processing",
        "nlp", "computer vision", "data science", "data analysis", "data visualization",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "xgboost",
        "lightgbm", "hugging face", "transformers", "bert", "gpt", "llm",
        "reinforcement learning", "time series", "regression", "classification",
        "clustering", "pca", "feature engineering",
    ],
    "Databases": [
        "sql", "mysql", "postgresql", "postgres", "sqlite", "mongodb", "redis",
        "cassandra", "oracle", "dynamodb", "firebase", "supabase", "elasticsearch",
        "neo4j", "influxdb", "mariadb", "nosql",
    ],
    "Cloud & DevOps": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
        "jenkins", "github actions", "gitlab ci", "ci/cd", "terraform", "ansible",
        "helm", "prometheus", "grafana", "nginx", "apache", "linux", "unix",
        "serverless", "lambda", "ec2", "s3",
    ],
    "Data Engineering": [
        "apache spark", "spark", "hadoop", "kafka", "airflow", "dbt", "etl",
        "data pipeline", "data warehouse", "snowflake", "databricks", "bigquery",
        "hive", "hbase", "flink", "nifi",
    ],
    "Tools & Platforms": [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
        "postman", "swagger", "figma", "notion", "trello", "vs code", "intellij",
        "jupyter", "colab", "excel", "tableau", "power bi", "looker",
    ],
    "Mobile Development": [
        "android", "ios", "flutter", "react native", "xamarin", "kotlin", "swift",
        "objective-c", "cordova", "ionic",
    ],
    "Soft Skills": [
        "leadership", "communication", "teamwork", "problem solving", "critical thinking",
        "time management", "project management", "agile", "scrum", "collaboration",
        "adaptability", "creativity", "analytical", "presentation", "mentoring",
    ],
    "Cybersecurity": [
        "cybersecurity", "penetration testing", "ethical hacking", "network security",
        "cryptography", "siem", "vulnerability assessment", "firewall", "owasp",
        "burp suite", "wireshark", "metasploit",
    ],
}

# Flatten skills list with category lookup
SKILL_CATEGORY_MAP: dict[str, str] = {}
for category, skills in SKILLS_DB.items():
    for skill in skills:
        SKILL_CATEGORY_MAP[skill.lower()] = category


# ─── Role → Required Skills mapping ─────────────────────────────────────────

ROLE_SKILLS = {
    "Data Scientist": [
        "python", "machine learning", "deep learning", "pandas", "numpy", "sql",
        "tensorflow", "scikit-learn", "data visualization", "statistics", "jupyter",
    ],
    "Web Developer": [
        "html", "css", "javascript", "react", "node", "rest api", "git", "sql", "typescript",
    ],
    "Backend Developer": [
        "python", "java", "node", "sql", "rest api", "docker", "git", "postgresql",
        "redis", "microservices",
    ],
    "Frontend Developer": [
        "html", "css", "javascript", "react", "typescript", "redux", "webpack",
        "figma", "git", "responsive design",
    ],
    "DevOps Engineer": [
        "docker", "kubernetes", "aws", "ci/cd", "terraform", "linux", "jenkins",
        "git", "ansible", "prometheus",
    ],
    "Mobile Developer": [
        "android", "kotlin", "swift", "react native", "flutter", "ios", "git", "rest api",
    ],
    "ML Engineer": [
        "python", "tensorflow", "pytorch", "machine learning", "docker", "kubernetes",
        "mlflow", "sql", "git", "aws",
    ],
    "Full Stack Developer": [
        "html", "css", "javascript", "react", "node", "python", "sql", "git", "rest api", "docker",
    ],
    "Data Engineer": [
        "python", "sql", "apache spark", "kafka", "airflow", "aws", "docker", "etl",
        "bigquery", "git",
    ],
    "Cybersecurity Analyst": [
        "network security", "penetration testing", "python", "linux", "firewall",
        "siem", "cryptography", "wireshark", "ethical hacking", "owasp",
    ],
}


def extract_skills(text: str) -> dict:
    """
    Extract skills from resume text.
    Returns dict: { category: [skills found in that category] }
    """
    text_lower = text.lower()
    found: dict[str, list[str]] = {cat: [] for cat in SKILLS_DB}

    for category, skills in SKILLS_DB.items():
        for skill in skills:
            # Use word boundary matching; handle special chars like c++, c#
            escaped = re.escape(skill)
            pattern = r'(?<![a-zA-Z])' + escaped + r'(?![a-zA-Z])'
            if re.search(pattern, text_lower):
                if skill not in found[category]:
                    found[category].append(skill)

    # Remove empty categories
    found = {k: v for k, v in found.items() if v}
    return found


def get_all_skills_flat(skills_by_category: dict) -> list[str]:
    """Flatten skills dict to a sorted list."""
    return sorted({s for skills in skills_by_category.values() for s in skills})


def detect_missing_skills(user_skills: list[str], target_role: str) -> dict:
    """
    For a given target role, detect which required skills are missing.
    Returns dict with 'required', 'present', 'missing', and 'match_percentage'.
    """
    required = ROLE_SKILLS.get(target_role, [])
    user_lower = [s.lower() for s in user_skills]
    present = [s for s in required if s.lower() in user_lower]
    missing = [s for s in required if s.lower() not in user_lower]
    match_pct = round((len(present) / len(required)) * 100, 1) if required else 0

    return {
        "role": target_role,
        "required": required,
        "present": present,
        "missing": missing,
        "match_percentage": match_pct,
    }


def get_career_recommendations(skills_by_category: dict) -> list[dict]:
    """
    Rank all predefined roles by skill match with the user's profile.
    Returns sorted list of { role, match_pct, present, missing }.
    """
    user_skills = get_all_skills_flat(skills_by_category)
    recommendations = []
    for role in ROLE_SKILLS:
        result = detect_missing_skills(user_skills, role)
        recommendations.append({
            "role": role,
            "match_percentage": result["match_percentage"],
            "present": result["present"],
            "missing": result["missing"],
        })
    recommendations.sort(key=lambda x: x["match_percentage"], reverse=True)
    return recommendations


def get_available_roles() -> list[str]:
    return list(ROLE_SKILLS.keys())
