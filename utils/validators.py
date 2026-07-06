"""
utils/validators.py

Input validation helpers used across the app.
"""

import os
from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB


def validate_resume_file(uploaded_file) -> None:
    """
    Validate a Streamlit UploadedFile object before processing it.

    Args:
        uploaded_file: The file object returned by st.file_uploader().

    Raises:
        ValueError: If the file type is unsupported or the file is too large/empty.
    """
    if uploaded_file is None:
        raise ValueError("No file was uploaded.")

    # Check extension
    _, ext = os.path.splitext(uploaded_file.name)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Please upload a PDF or DOCX file."
        )

    # Check file size (Streamlit UploadedFile has a .size attribute in bytes)
    size_mb = uploaded_file.size / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(
            f"File is too large ({size_mb:.1f} MB). Max allowed size is {MAX_FILE_SIZE_MB} MB."
        )

    if uploaded_file.size == 0:
        raise ValueError("The uploaded file is empty.")


def validate_job_description(jd_text: str) -> None:
    """
    Validate that a job description was actually provided.

    Args:
        jd_text: The pasted job description text.

    Raises:
        ValueError: If the text is empty or too short to be meaningful.
    """
    if not jd_text or not jd_text.strip():
        raise ValueError("Job description cannot be empty. Please paste a job description.")

    if len(jd_text.strip()) < 30:
        raise ValueError("Job description seems too short. Please paste the full job description.")
