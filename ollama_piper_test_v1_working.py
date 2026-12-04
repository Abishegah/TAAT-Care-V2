
import time
import wave
import winsound
import requests

from pathlib import Path
from piper import PiperVoice

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR / "models" / "tts"
    / "en_US-lessac-medium.onnx"
)

OUTPUT_DIR = BASE_DIR / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_FILE = OUTPUT_DIR / "taat_reply.wav"

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"

SYSTEM_PROMPT = (
    "You are TAAT, a friendly and helpful AI companion. "
    "Your name is pronounced like tart without the r sound "
    "before the final t, rhyming with cart. "
    "Speak naturally and warmly. "
    "Use simple English and give concise spoken answers. "
    "Usually respond in one or two short sentences. "
    "Do not use emojis or markdown formatting."
)

print("=" * 50)
print("TAAT CARE - OLLAMA AND PIPER TEST")
print("=" * 50)

print("\nLoading Piper voice model...")

load_start = time.perf_counter()
voice = PiperVoice.load(str(MODEL_PATH))

print(
    f"Piper loaded in "
    f"{time.perf_counter() - load_start:.2f} seconds."
)


def speak(text):

    start = time.perf_counter()

    with wave.open(str(AUDIO_FILE), "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)

    synthesis_time = time.perf_counter() - start

    print(f"Speech generation: {synthesis_time:.2f} seconds")

    return synthesis_time


def play_audio():

    winsound.PlaySound(
        str(AUDIO_FILE),
        winsound.SND_FILENAME
    )


def get_ai_response(question):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "num_ctx": 2048,
                "num_predict": 100,
                "temperature": 0.5
            }
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["message"]["content"].strip()


print("\nTAAT is ready.")
print("Type 'exit' to stop the test.")

greeting = "Hello! I am TAAT. How can I help you today?"

print(f"\nTAAT: {greeting}")

speak(greeting)
play_audio()

try:

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("TAAT test stopped.")
            break

        if not question:
            continue

        try:

            start = time.perf_counter()

            print("TAAT is thinking...")

            answer = get_ai_response(question)

            ai_time = time.perf_counter() - start

            if not answer:
                print("Ollama returned an empty response.")
                continue

            print(f"\nTAAT: {answer}")
            print(f"AI response time: {ai_time:.2f} seconds")

            speak(answer)

            ready_time = time.perf_counter() - start

            print(
                f"Total time before playback: "
                f"{ready_time:.2f} seconds"
            )

            print("TAAT is speaking...")

            play_audio()

            print("Playback completed.")

        except Exception as error:

            print(f"Test error: {error}")

except KeyboardInterrupt:

    print("\nTAAT test stopped.")
