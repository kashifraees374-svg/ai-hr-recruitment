import os
from app.services.pdf_reader import extract_text_from_pdf
from app.services.docx_reader import extract_text_from_docx


class UnsupportedFileType(Exception):
    pass


def extract_text(file_path: str) -> str:
    """
    Single entry point — detects file type and routes to correct reader.
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif ext == ".docx":
        text = extract_text_from_docx(file_path)
    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        raise UnsupportedFileType(f"Unsupported file type: {ext}")

    if not text.strip():
        raise ValueError("No text could be extracted — file may be empty or scanned/image-based.")

    return text