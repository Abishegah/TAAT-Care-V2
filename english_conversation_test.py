
import sounddevice as sd
import numpy as np
import requests
import json
import time

from scipy.signal import resample_poly
from faster_whisper import WhisperModel
from faster_whisper.vad import get_vad_model
from collections import deque


# ==========================================
# MICROPHONE CONFIGURATION
# ==========================================

SAMPLE_RATE = 44100
MIC_DEVICE = 1
BLOCK_SIZE = 8820

BLOCK_DURATION = BLOCK_SIZE / SAMPLE_RATE


# ==========================================
# VOICE ACTIVITY DETECTION
# ==========================================

START_THRESHOLD = 0.75
CONTINUE_THRESHOLD = 0.45

MIN_SPEECH_DURATION = 0.4
SILENCE_DURATION = 1.0
MAX_RECORDING_DURATION = 30


# ==========================================
# OLLAMA CONFIGURATION
# ==========================================

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

MAX_HISTORY_TURNS = 5

SYSTEM_PROMPT = """
You are TAAT, a friendly AI companion robot.
Your name is TAAT, pronounced to rhyme with cart.

Be caring, calm, helpful and respectful.
Speak in simple, natural English.

Usually respond in one or two short sentences.
Remember relevant information from the conversation.
Use previous messages to understand follow-up questions.

Do not invent personal information about the user.
Do not use emojis or Markdown formatting.

You can answer questions and have conversations.
Do not claim to set reminders, manage calendars,
perform physical actions or control devices unless
those capabilities are explicitly available.

Be honest when you do not know something.
"""

history = []


# ==========================================
# LOAD EXISTING MODELS
# ==========================================

print("Loading Silero VAD...")
vad_model = get_vad_model()

print("Loading Whisper Base...")

whisper_model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8",
    local_files_only=True
)


# ==========================================
# AUTOMATIC SPEECH RECORDING
# ==========================================

def record_speech():

    audio_history = np.zeros(0, dtype=np.float32)

    pre_buffer = deque(maxlen=5)

    recording = []

    speaking = False
    speech_blocks = 0
    silent_blocks = 0

    print("\nListening... Speak naturally.")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE,
        blocksize=BLOCK_SIZE
    ) as stream:

        while True:

            audio, overflowed = stream.read(BLOCK_SIZE)

            if overflowed:
                print("Audio input overflow detected.")

            audio = resample_poly(
                audio.flatten(), 160, 441
            ).astype(np.float32)

            audio_history = np.concatenate(
                [audio_history, audio]
            )[-16384:]

            padded = np.pad(
                audio_history,
                ((-len(audio_history)) % 512, 0)
            )

            probabilities = vad_model(padded)

            recent = probabilities[-6:]

            start_confirmed = (
                np.count_nonzero(
                    recent >= START_THRESHOLD
                ) >= 4
            )

            speech_continues = (
                np.count_nonzero(
                    recent >= CONTINUE_THRESHOLD
                ) >= 2
            )

            if not speaking:

                pre_buffer.append(audio.copy())

                if start_confirmed:
                    speech_blocks += 1
                else:
                    speech_blocks = 0

                if (
                    speech_blocks * BLOCK_DURATION
                    >= MIN_SPEECH_DURATION
                ):

                    speaking = True

                    recording = list(pre_buffer)

                    silent_blocks = 0
                    speech_blocks = 0

                    print("Speech detected!")
                    print("Recording...")

            else:

                recording.append(audio.copy())

                if speech_continues:
                    silent_blocks = 0
                else:
                    silent_blocks += 1

                duration = (
                    len(recording) * BLOCK_DURATION
                )

                if (
                    silent_blocks * BLOCK_DURATION
                    >= SILENCE_DURATION
                    or duration >= MAX_RECORDING_DURATION
                ):

                    recorded_audio = np.concatenate(
                        recording
                    )

                    print("Recording completed!")

                    return recorded_audio, duration


# ==========================================
# SPEECH TO TEXT
# ==========================================

def transcribe_speech(recorded_audio):

    print("Recognizing your speech...")

    start_time = time.perf_counter()

    segments, info = whisper_model.transcribe(
        recorded_audio,
        language="en",
        vad_filter=True,
        initial_prompt=(
            "TAAT Care is an AI companion robot."
        )
    )

    user_input = " ".join(
        segment.text for segment in segments
    ).strip()

    elapsed = time.perf_counter() - start_time

    print(f"Transcription time: {elapsed:.2f} seconds")

    return user_input


# ==========================================
# OLLAMA AI RESPONSE
# ==========================================

def get_ai_response(user_input):

    global history

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ] + history + [
        {
            "role": "user",
            "content": user_input
        }
    ]

    print("TAAT is thinking...")

    start_time = time.perf_counter()

    first_token_time = None
    full_response = ""
    completed = False

    with requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": True,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.5,
                "num_predict": 80,
                "num_ctx": 2048
            }
        },
        stream=True,
        timeout=120
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines(chunk_size=1):

            if not line:
                continue

            data = json.loads(line)

            if "error" in data:
                raise RuntimeError(data["error"])

            content = data.get(
                "message", {}
            ).get("content", "")

            if content:

                if first_token_time is None:

                    first_token_time = (
                        time.perf_counter() - start_time
                    )

                    print("\nTAAT: ", end="", flush=True)

                print(content, end="", flush=True)

                full_response += content

            if data.get("done"):

                completed = True
                break

    total_time = time.perf_counter() - start_time

    print()

    if completed and full_response.strip():

        history.append({
            "role": "user",
            "content": user_input
        })

        history.append({
            "role": "assistant",
            "content": full_response.strip()
        })

        history = history[-(MAX_HISTORY_TURNS * 2):]

    else:

        print("Incomplete response. Memory not updated.")

    if first_token_time is not None:

        print(
            f"First token time: "
            f"{first_token_time:.2f} seconds"
        )

    print(f"Total AI response time: {total_time:.2f} seconds")

    print(f"Stored conversation turns: {len(history) // 2}")

    return full_response.strip() if completed else ""


# ==========================================
# MAIN CONVERSATION LOOP
# ==========================================

def main():

    print("\n====================================")
    print("TAAT CARE - ENGLISH CONVERSATION")
    print("====================================")
    print("Speech recognition: Whisper Base")
    print("AI model:", MODEL_NAME)
    print("Memory: Last 5 conversation turns")
    print("All models loaded successfully.")
    print("Press Ctrl+C to stop.")
    print("====================================")

    try:

        while True:

            recorded_audio, duration = record_speech()

            print(f"Recording duration: {duration:.2f} seconds")

            try:

                user_input = transcribe_speech(recorded_audio)

                if not user_input:

                    print("No clear speech recognized.")
                    continue

                print("\nYou:", user_input)

                get_ai_response(user_input)

            except (
                requests.exceptions.RequestException,
                ValueError,
                RuntimeError
            ) as error:

                print(f"\nConversation error: {error}")

    except KeyboardInterrupt:

        print("\nTAAT conversation test stopped.")


if __name__ == "__main__":
    main()
