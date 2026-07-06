"""
config.py

Central configuration for the AI Resume Analyzer project.
Keeping all settings in one place makes the app easier to maintain
and easier to explain in interviews.
"""

import os
from dotenv import load_dotenv

# Load variables from a local .env file (if present) into environment variables.
# override=True ensures .env always wins over any stale environment variable
# that may already be set in the terminal/OS session (common cause of "config
# changes not taking effect" bugs).
load_dotenv(override=True)

# ---------------------------------------------------------------------------
# App-level settings
# ---------------------------------------------------------------------------
APP_NAME = "AI Resume Analyzer"

# Folder where uploaded resumes are temporarily stored
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")

# Allowed resume file types
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

# Max upload size in MB (used for validation in utils)
MAX_FILE_SIZE_MB = 5

# ---------------------------------------------------------------------------
# Database settings
# ---------------------------------------------------------------------------
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "database", "resume_analyzer.db")

# ---------------------------------------------------------------------------
# LLM / Gemini settings
# ---------------------------------------------------------------------------
import streamlit as st

try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Basic startup check helper (used later once AI module is built)
def validate_config():
    """Raise a clear error early if required config is missing."""
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not set. Please add it to your .env file. "
            "See .env.example for reference."
        )
