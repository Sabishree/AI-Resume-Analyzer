"""
utils/file_handler.py

Handles saving uploaded Streamlit files to the local uploads/ folder
so they can be read by the PDF/DOCX parsers.
"""

import os
import uuid

from config import UPLOAD_FOLDER


def save_uploaded_file(uploaded_file) -> str:
    """
    Save a Streamlit UploadedFile to the uploads/ folder with a unique name
    (avoids collisions if two people upload files with the same name).

    Args:
        uploaded_file: The file object returned by st.file_uploader().

    Returns:
        The full path to the saved file on disk.
    """
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    _, ext = os.path.splitext(uploaded_file.name)
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return file_path
