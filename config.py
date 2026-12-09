
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv("APP_NAME", "TAAT Care")
APP_VERSION = os.getenv("APP_VERSION", "2.0.0")

# Ollama configuration
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434"
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b"
)

OLLAMA_KEEP_ALIVE = "30m"

# Language configuration
DEFAULT_LANGUAGE = "en"

SUPPORTED_LANGUAGES = ["en", "ta", "si"]

LANGUAGE_NAMES = {
    "en": "English",
    "ta": "Tamil",
    "si": "Sinhala"
}

# Audio configuration
mic_value = os.getenv("MIC_DEVICE", "").strip()
MIC_DEVICE = int(mic_value) if mic_value else None

SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", "44100"))
BLOCK_SIZE = int(SAMPLE_RATE * 0.2)

# Speech recognition
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"

# Wake word configuration
WAKE_PHRASES = (
    "hey taat",
    "hey tart",
    "hey tat",
    "hey tot",
    "hey taught"
)

CONVERSATION_TIMEOUT = 30
MAX_HISTORY_TURNS = 5

# Text-to-speech configuration
# Text-to-speech configuration

PIPER_MODEL_PATH = (
    BASE_DIR / "models" / "tts" /
    "en_US-lessac-medium.onnx"
)

TAMIL_TTS_VOICE = "ta-LK-SaranyaNeural"
TAMIL_TTS_RATE = "+0%"
TAMIL_TTS_VOLUME = "+0%"

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
