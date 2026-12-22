import os
from dotenv import load_dotenv

load_dotenv()

# Groq Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# MongoDB Configuration
MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "ai_lms")

# ChromaDB Configuration
CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")

# Application Configuration
UPLOAD_FOLDER = "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = ["pdf", "doc", "docx"]

# Authentication Configuration
INSTRUCTOR_INVITE_CODE = os.getenv("INSTRUCTOR_INVITE_CODE")


def validate_settings():
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing in .env")

    if not MONGO_URI:
        raise ValueError("MONGO_URI is missing in .env")

    if not INSTRUCTOR_INVITE_CODE:
        raise ValueError("INSTRUCTOR_INVITE_CODE is missing in .env")