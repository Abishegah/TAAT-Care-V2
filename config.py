import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv("APP_NAME", "TAAT Care")
APP_VERSION = os.getenv("APP_VERSION", "2.0.0")

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434"
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b"
)

DEFAULT_LANGUAGE = os.getenv(
    "DEFAULT_LANGUAGE",
    "en"
)

SUPPORTED_LANGUAGES = os.getenv(
    "SUPPORTED_LANGUAGES",
    "en,ta,si"
).split(",")
