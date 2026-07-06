"""
database_manager/db_manager.py

Handles all SQLite operations for the analysis_history table:
- Creating the table if it doesn't exist
- Saving a new analysis
- Fetching past analyses for the History page

Skills/suggestions lists are stored as JSON strings in the database
(SQLite has no native list type) and decoded back into lists when read.
"""

import sqlite3
import json
import os
from datetime import datetime

from config import DATABASE_PATH


def _get_connection():
    """Create the database folder if needed and return a connection."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def init_db():
    """Create the analysis_history table if it doesn't already exist."""
    conn = _get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_name TEXT NOT NULL,
                ats_score INTEGER,
                matched_skills TEXT,
                missing_skills TEXT,
                summary TEXT,
                suggestions TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()


def save_analysis(
    resume_name: str,
    ats_score: int,
    matched_skills: list,
    missing_skills: list,
    summary: str,
    suggestions: list,
) -> None:
    """
    Save one completed analysis into the history table.

    Args:
        resume_name: Original uploaded file name.
        ats_score: Integer score 0-100.
        matched_skills: List of matching skill strings.
        missing_skills: List of missing skill strings.
        summary: The professional_summary text.
        suggestions: List of improvement suggestion strings.
    """
    conn = _get_connection()
    try:
        conn.execute(
            """
            INSERT INTO analysis_history
                (resume_name, ats_score, matched_skills, missing_skills, summary, suggestions, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                resume_name,
                ats_score,
                json.dumps(matched_skills),
                json.dumps(missing_skills),
                summary,
                json.dumps(suggestions),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def get_all_analyses() -> list:
    """
    Fetch all saved analyses, most recent first.

    Returns:
        A list of dicts, one per saved analysis, with skills/suggestions
        decoded back into Python lists.
    """
    conn = _get_connection()
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM analysis_history ORDER BY created_at DESC"
        ).fetchall()

        results = []
        for row in rows:
            results.append({
                "id": row["id"],
                "resume_name": row["resume_name"],
                "ats_score": row["ats_score"],
                "matched_skills": json.loads(row["matched_skills"] or "[]"),
                "missing_skills": json.loads(row["missing_skills"] or "[]"),
                "summary": row["summary"],
                "suggestions": json.loads(row["suggestions"] or "[]"),
                "created_at": row["created_at"],
            })
        return results
    finally:
        conn.close()
