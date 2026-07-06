"""
parser/pdf_parser.py

Extracts raw text from PDF resumes using PyPDF2.
"""

import PyPDF2


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all readable text from a PDF file.

    Args:
        file_path: Path to the PDF file on disk.

    Returns:
        The extracted text as a single string.

    Raises:
        ValueError: If the file cannot be read or contains no extractable text.
    """
    try:
        text_parts = []
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)

            if reader.is_encrypted:
                raise ValueError("This PDF is password-protected. Please upload an unlocked file.")

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        full_text = "\n".join(text_parts).strip()

        if not full_text:
            raise ValueError(
                "No readable text found in this PDF. It might be a scanned image "
                "rather than a text-based document."
            )

        return full_text

    except ValueError:
        # Re-raise our own clear validation errors as-is
        raise
    except Exception as e:
        # Catch corrupted files, unreadable formats, etc.
        raise ValueError(f"Failed to read PDF file: {e}")
