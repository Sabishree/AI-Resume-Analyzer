"""
utils/text_cleaner.py

Helper functions to clean extracted resume text before sending it to the AI.
"""

import re


def clean_text(raw_text: str) -> str:
    """
    Clean extracted resume text by removing extra whitespace, weird symbols,
    and normalizing line breaks — without deleting meaningful content.

    Args:
        raw_text: The raw text extracted from a PDF/DOCX.

    Returns:
        Cleaned, normalized plain text.
    """
    if not raw_text:
        return ""

    text = raw_text

    # Normalize different line-break styles to a single newline
    text = re.sub(r"\r\n|\r", "\n", text)

    # Remove non-printable / control characters (keep tabs and newlines)
    text = re.sub(r"[^\x20-\x7E\n\t]", "", text)

    # Collapse multiple spaces/tabs into a single space
    text = re.sub(r"[ \t]+", " ", text)

    # Collapse 3+ blank lines into a max of 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Strip leading/trailing whitespace on each line
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(lines)

    return text.strip()
