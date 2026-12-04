
import sounddevice as sd
import wave
import io
import numpy as np
import re

from pathlib import Path
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
from piper import PiperVoice

from intelligence.ollama_service import generate_response
from intelligence.conversation_memory import ConversationMemory


print("Loading Whisper...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8",
    local_files_only=True
)

print("Loading TAAT voice...")

voice_path = (
    Path(__file__).resolve().parent
    / "models"
    / "tts"
    / "en_US-lessac-medium.onnx"
)

voice = PiperVoice.load(str(voice_path))

memory = ConversationMemory(max_exchanges=10)


def speak(text):

    spoken_text = re.sub(
        r"\bTAAT\b",
        "Tart",
        text,
        flags=re.IGNORECASE
    )

    with io.BytesIO() as buffer:

        with wave.open(buffer, "wb") as wav_file:
            voice.synthesize_wav(spoken_text, wav_file)

        buffer.seek(0)

        with wave.open(buffer, "rb") as wav_file:
            sample_rate = wav_file.getframerate()
            audio = np.frombuffer(
                wav_file.readframes(wav_file.getnframes()),
                dtype=np.int16
            )

        print("TAAT is speaking...")

        sd.play(audio, samplerate=sample_rate)
        sd.wait()


print("\nTAAT Care Voice Test")
print("Press Enter to speak.")
print("Type exit to close.")

greeting = "Hello! I am TAAT Care. How can I help you today?"

print("TAAT:", greeting)
speak(greeting)


while True:

    command = input("\nPress Enter: ").strip()

    if command.lower() == "exit":
        print("TAAT: Goodbye!")
        speak("Goodbye! Have a wonderful day.")
        break

    print("Speak now! Recording for 10 seconds...")

    audio = sd.rec(
        44100 * 10,
        samplerate=44100,
        channels=1,
        dtype="float32",
        device=1
    )

    sd.wait()

    print("Recognizing your speech...")

    audio = resample_poly(
        audio.flatten(), 160, 441
    )

    segments, info = model.transcribe(
        audio,
        language="en",
        vad_filter=True,
        initial_prompt="TAAT Care is an AI companion robot."
    )

    user_input = " ".join(
        s.text for s in segments
    ).strip()

    if not user_input:
        print("No speech detected. Please try again.")
        continue

    print("You:", user_input)
    print("TAAT is thinking...")

    try:

        reply = generate_response(
            user_input,
            memory.get_messages()
        )

        memory.add_exchange(user_input, reply)

        print("TAAT:", reply)

    except Exception as error:
        print("AI response failed:", error)
        continue

    try:
        speak(reply)

    except Exception as error:
        print("Speech playback failed:", error)
