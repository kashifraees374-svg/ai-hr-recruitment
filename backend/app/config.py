import os
from pathlib import Path
from dotenv import load_dotenv

# .env file ko load karne ke liye yeh function call zaroori hai
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_RESUME_EXT = {".pdf", ".docx"}
ALLOWED_JD_EXT = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 5

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/recruitment.db")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")