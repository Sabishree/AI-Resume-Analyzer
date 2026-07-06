"""
parser/resume_parser.py

Unified entry point for resume text extraction.
Detects file type and delegates to the correct parser (PDF or DOCX),
then cleans the result before returning it.
"""

import os

from parser.pdf_parser import extract_text_from_pdf
from parser.docx_parser import extract_text_from_docx
from utils.text_cleaner import clean_text


def parse_resume(file_path: str) -> str:
    """
    Extract and clean text from a resume file (PDF or DOCX).

    Args:
        file_path: Path to the resume file saved on disk.

    Returns:
        Cleaned resume text ready for AI analysis.

    Raises:
        ValueError: If the file type is unsupported or extraction fails.
    """
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()

    if ext == ".pdf":
        raw_text = extract_text_from_pdf(file_path)
    elif ext == ".docx":
        raw_text = extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

    return clean_text(raw_text)
