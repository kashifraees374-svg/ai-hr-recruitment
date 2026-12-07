import fitz  # PyMuPDF


def extract_text_from_pdf(file_path: str) -> str:
    """
    PDF se text nikalta hai. Agar file corrupt/unreadable hai,
    saaf error message ke saath fail hota hai (server crash nahi karta).
    """
    try:
        with fitz.open(file_path) as doc:
            text_parts = []
            for page in doc:
                page_text = page.get_text("text")
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        raise ValueError(f"Corrupted or unreadable PDF file: {e}")

    full_text = "\n".join(text_parts)
    return clean_text(full_text)


def clean_text(text: str) -> str:
    """Extra whitespace aur blank lines hataata hai."""
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)