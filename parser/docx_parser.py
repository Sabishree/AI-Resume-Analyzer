"""
parser/docx_parser.py

Extracts raw text from DOCX resumes using python-docx.
"""

import docx


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract all readable text from a DOCX file, including paragraphs and tables
    (many resumes use tables for layout).

    Args:
        file_path: Path to the DOCX file on disk.

    Returns:
        The extracted text as a single string.

    Raises:
        ValueError: If the file cannot be read or contains no extractable text.
    """
    try:
        document = docx.Document(file_path)
        text_parts = []

        # Extract paragraph text
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract text from tables (common in resume layouts)
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)

        full_text = "\n".join(text_parts).strip()

        if not full_text:
            raise ValueError("No readable text found in this DOCX file.")

        return full_text

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Failed to read DOCX file: {e}")
