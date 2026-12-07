from docx import Document
from docx.opc.exceptions import PackageNotFoundError
import re


def clean_line(text: str) -> str:
    """Removes checkbox symbols and extra spaces from a line."""
    text = text.replace("☐", "").replace("☑", "")
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    """
    DOCX se text nikalta hai (paragraphs + tables).
    Agar file corrupt/invalid hai, saaf error ke saath fail hota hai.
    """
    try:
        doc = Document(file_path)
    except PackageNotFoundError:
        raise ValueError("Corrupted or unreadable DOCX file (not a valid Word document).")
    except Exception as e:
        raise ValueError(f"Corrupted or unreadable DOCX file: {e}")

    lines = []

    for para in doc.paragraphs:
        cleaned = clean_line(para.text)
        if cleaned:
            lines.append(cleaned)

    for table in doc.tables:
        for row in table.rows:
            cells = [clean_line(cell.text) for cell in row.cells if clean_line(cell.text)]
            unique_cells = list(dict.fromkeys(cells))
            if unique_cells:
                lines.append(" | ".join(unique_cells))

    return "\n".join(lines)