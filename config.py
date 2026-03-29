import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent

DATA_DIR = BASE_DIR / "data"
INDEX_DIR = BASE_DIR / "data" / "index"
EXPORT_DIR = BASE_DIR / "data" / "exports"

DATA_DIR.mkdir(exist_ok=True)
INDEX_DIR.mkdir(exist_ok=True)
EXPORT_DIR.mkdir(exist_ok=True)

LLM_MODEL_ID = os.getenv("LLM_MODEL_ID", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")
EMBEDDING_MODEL_ID = os.getenv("EMBEDDING_MODEL_ID", "sentence-transformers/all-MiniLM-L6-v2")

LLM_MAX_NEW_TOKENS = int(os.getenv("LLM_MAX_NEW_TOKENS", "512"))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
LLM_DEVICE = os.getenv("LLM_DEVICE", "cpu")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
TOP_K_VECTOR = int(os.getenv("TOP_K_VECTOR", "5"))
TOP_K_BM25 = int(os.getenv("TOP_K_BM25", "5"))
TOP_K_FINAL = int(os.getenv("TOP_K_FINAL", "5"))

TEAMS_APP_ID = os.getenv("TEAMS_APP_ID", "")
TEAMS_APP_PASSWORD = os.getenv("TEAMS_APP_PASSWORD", "")
BOT_PORT = int(os.getenv("BOT_PORT", "3978"))

PDF_TITLE = os.getenv("PDF_TITLE", "AI Insights Report")
PDF_AUTHOR = os.getenv("PDF_AUTHOR", "Local Agent System")
