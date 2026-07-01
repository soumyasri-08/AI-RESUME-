"""
database.py
Location: utils/database.py
Purpose: SQLite database operations for storing analysis history and user sessions.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "resume_analyzer.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT,
            email       TEXT,
            filename    TEXT,
            ats_score   INTEGER,
            skills_json TEXT,
            sections_json TEXT,
            jd_similarity REAL,
            target_role TEXT,
            created_at  TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id INTEGER,
            rating      INTEGER,
            comment     TEXT,
            created_at  TEXT,
            FOREIGN KEY (analysis_id) REFERENCES analyses(id)
        )
    """)

    conn.commit()
    conn.close()


def save_analysis(
    name: str,
    email: str,
    filename: str,
    ats_score: int,
    skills: list,
    sections_present: dict,
    jd_similarity: float = 0.0,
    target_role: str = "",
) -> int:
    """Insert a new analysis record and return its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO analyses
           (name, email, filename, ats_score, skills_json, sections_json,
            jd_similarity, target_role, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            name,
            email,
            filename,
            ats_score,
            json.dumps(skills),
            json.dumps(sections_present),
            jd_similarity,
            target_role,
            datetime.now().isoformat(),
        ),
    )
    row_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return row_id


def get_all_analyses() -> list[dict]:
    """Retrieve all analysis records as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analyses ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    # Deserialise JSON fields
    for row in rows:
        try:
            row["skills_json"] = json.loads(row["skills_json"])
        except Exception:
            row["skills_json"] = []
        try:
            row["sections_json"] = json.loads(row["sections_json"])
        except Exception:
            row["sections_json"] = {}
    return rows


def get_analysis_by_id(analysis_id: int) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        d = dict(row)
        try:
            d["skills_json"] = json.loads(d["skills_json"])
        except Exception:
            d["skills_json"] = []
        try:
            d["sections_json"] = json.loads(d["sections_json"])
        except Exception:
            d["sections_json"] = {}
        return d
    return None


def delete_analysis(analysis_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def get_stats() -> dict:
    """Return aggregate statistics over all analyses."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total, AVG(ats_score) as avg_score, MAX(ats_score) as max_score FROM analyses")
    row = dict(cursor.fetchone())
    conn.close()
    return {
        "total_analyses": row["total"] or 0,
        "avg_ats_score": round(row["avg_score"] or 0, 1),
        "max_ats_score": row["max_score"] or 0,
    }
