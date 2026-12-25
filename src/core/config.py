from pathlib import Path
from dotenv import load_dotenv
import os

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"
SECRET_DIR = DATA_DIR / "secrets"
UPLOAD_DIR = DATA_DIR / "uploads"
DATABASE_DIR = DATA_DIR / "database"


# Frontend
SRC_DIR = PROJECT_ROOT / "src"
FRONT_END_DIR = SRC_DIR / "front_end"

CHAT_BOT_UI = FRONT_END_DIR / "chat_bot_ui.py"
AUTH_UI = FRONT_END_DIR / "auth_ui.py"

DB_PATH = DATABASE_DIR / "portfolio.db"
PDF_PATH = UPLOAD_DIR / "financial_rag_test_scenarios.pdf"


QDRANT_URL = os.getenv(
    "QDRANT_URL",
    "http://localhost:6333"
)


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TWELVE_DATA_API_KEY = os.getenv("TWELVE_DATA_API_KEY")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_DIR.mkdir(parents=True, exist_ok=True)