
import time
import wave
import winsound
import requests

from pathlib import Path
from piper import PiperVoice

# ==============================
# CONFIGURATION
# ==============================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR / "models" / "tts"
    / "en_US-lessac-medium.onnx"
)

OUTPUT_DIR = BASE_DIR / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_FILE = OUTPUT_DIR / "taat_memory_reply.wav"

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"

MAX_HISTORY_TURNS = 5

SYSTEM_PROMPT = """
You are TAAT, a friendly AI companion robot.
Your name is TAAT, pronounced to rhyme with cart.

Be caring, calm, helpful and respectful.
Speak in simple, natural English.

Usually respond in one or two short sentences.

Use previous conversation messages to understand
follow-up questions.

Remember facts explicitly shared by the user.
Do not invent personal information.

When asked what you remember, report only facts
actually provided by the user.

If information is unavailable, say you do not know.

Do not use emojis or Markdown formatting.

Do not claim to perform physical actions,
set reminders or control devices unless
those capabilities are available.
"""

history = []

# ==============================
# LOAD PIPER
# ==============================

print("=" * 50)
print("TAAT CARE - SPOKEN CONVERSATION MEMORY")
print("=" * 50)

print("\nLoading Piper voice model...")

load_start = time.perf_counter()

voice = PiperVoice.load(str(MODEL_PATH))

print(
    f"Piper loaded in "
    f"{time.perf_counter() - load_start:.2f} seconds."
)

# ==============================
# SPEECH GENERATION
# ==============================

def speak(text):

    start = time.perf_counter()

    with wave.open(str(AUDIO_FILE), "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)

    synthesis_time = time.perf_counter() - start

    print(
        f"Speech generation: "
        f"{synthesis_time:.2f} seconds"
    )

    print("TAAT is speaking...")

    winsound.PlaySound(
        str(AUDIO_FILE),
        winsound.SND_FILENAME
    )

    print("Playback completed.")


# ==============================
# OLLAMA CONVERSATION
# ==============================

def get_ai_response(question):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ] + history + [
        {
            "role": "user",
            "content": question
        }
    ]

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.3,
                "num_predict": 100,
                "num_ctx": 2048
            }
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("done"):
        raise RuntimeError("Incomplete AI response.")

    answer = data["message"]["content"].strip()

    return answer


# ==============================
# MEMORY MANAGEMENT
# ==============================

def update_memory(question, answer):

    history.append({
        "role": "user",
        "content": question
    })

    history.append({
        "role": "assistant",
        "content": answer
    })

    max_messages = MAX_HISTORY_TURNS * 2

    if len(history) > max_messages:
        del history[:-max_messages]


# ==============================
# MAIN PROGRAM
# ==============================

print("\nTAAT is ready.")
print("Memory: Last 5 conversation turns")
print("Type 'clear' to reset memory.")
print("Type 'exit' to stop.")

greeting = "Hello! I am TAAT. How can I help you today?"

print(f"\nTAAT: {greeting}")

try:

    speak(greeting)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("TAAT conversation test stopped.")
            break

        if question.lower() == "clear":

            history.clear()

            print("Conversation memory cleared.")

            speak("I have cleared our conversation memory.")

            continue

        if not question:
            continue

        try:

            start = time.perf_counter()

            print("TAAT is thinking...")

            answer = get_ai_response(question)

            ai_time = time.perf_counter() - start

            if not answer:

                print("Empty response received.")
                continue

            print(f"\nTAAT: {answer}")

            print(
                f"AI response time: "
                f"{ai_time:.2f} seconds"
            )

            update_memory(question, answer)

            print(
                f"Stored conversation turns: "
                f"{len(history) // 2}"
            )

            speak(answer)

            total_time = time.perf_counter() - start

            print(
                f"Total time including playback: "
                f"{total_time:.2f} seconds"
            )

        except Exception as error:

            print(f"Test error: {error}")

except KeyboardInterrupt:

    print("\nTAAT conversation test stopped.")
