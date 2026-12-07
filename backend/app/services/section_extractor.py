# Ye headings hum resume mein dhoondenge — inke neeche wala content important माना jayega
IMPORTANT_HEADINGS = [
    "skills", "technical skills", "core skills",
    "experience", "work experience", "professional experience",
    "projects", "work history",
]

# Ye headings aane par hum capturing band kar denge (matlab important section khatam ho gaya)
STOP_HEADINGS = [
    "education", "objective", "personal information",
    "references", "certifications", "hobbies", "interests",
]


def extract_important_sections(text: str) -> str:
    """
    Resume text mein se sirf Skills/Experience/Projects section ka content nikalta hai.
    Agar koi bhi heading detect na ho, to poora original text hi return kar deta hai
    (taake kuch bhi missed na ho).
    """
    lines = text.split("\n")
    important_lines = []
    capturing = False

    for line in lines:
        line_clean = line.strip()
        line_lower = line_clean.lower()

        if any(heading in line_lower for heading in IMPORTANT_HEADINGS):
            capturing = True
            continue

        if any(heading in line_lower for heading in STOP_HEADINGS):
            capturing = False
            continue

        if capturing and line_clean:
            important_lines.append(line_clean)

    result = "\n".join(important_lines)

    if result.strip() == "":
        return text

    return result