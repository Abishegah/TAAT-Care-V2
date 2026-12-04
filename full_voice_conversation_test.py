
import sounddevice as sd
import numpy as np
import requests
import json
import time
import wave
import winsound
from pathlib import Path
from piper import PiperVoice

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

ENERGY_THRESHOLD_DBFS = -43.0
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

SYSTEM_PROMPT = "\nYou are TAAT, a friendly AI companion robot.\nYour name is TAAT, pronounced to rhyme with cart.\n\nBe caring, calm, helpful and respectful.\nSpeak in simple, natural English.\n\nRespond naturally according to the user's needs. Keep casual replies short. Give detailed explanations when requested. When telling stories, provide a coherent beginning, middle and ending. Avoid unnecessary grammar corrections. Never invent facts or claim unavailable abilities.\n\nUse previous conversation messages to understand\nfollow-up questions.\n\nRemember facts explicitly shared by the user.\nDo not invent personal information.\n\nWhen asked what you remember, report only facts\nactually provided by the user.\n\nIf information is unavailable, say you do not know.\n\nDo not use emojis or Markdown formatting.\n\nDo not claim to perform physical actions,\nset reminders or control devices unless\nthose capabilities are available.\n"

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

def record_speech(timeout=None):

    audio_history = np.zeros(0, dtype=np.float32)

    pre_buffer = deque(maxlen=5)

    recording = []

    wait_started = time.monotonic()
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

            if not speaking and timeout is not None:
                if time.monotonic() - wait_started >= timeout:
                    return None, 0.0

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
            rms = float(np.sqrt(np.mean(audio ** 2)))
            energy_dbfs = 20 * np.log10(max(rms, 1e-10))
            probabilities = vad_model(padded)

            recent = probabilities[-6:]

            start_confirmed = (
                energy_dbfs >= ENERGY_THRESHOLD_DBFS
                and np.count_nonzero(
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

                    print(
                        f"Speech trigger: Energy={energy_dbfs:.1f} dBFS, "
                        f"VAD={float(np.max(recent)):.3f}"
                    )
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
        initial_prompt=None,
        condition_on_previous_text=False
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

def get_response_limit(user_input):

    text = user_input.lower()

    if any(word in text for word in (
        "story", "whole story", "full story",
        "don't summarize", "do not summarize"
    )):
        return 700

    if any(word in text for word in (
        "in detail", "explain", "step by step",
        "tell me more", "elaborate", "continue"
    )):
        return 350

    if len(text.split()) <= 4 and any(
        word in text.split()
        for word in ("hello", "hi", "hey", "thanks")
    ):
        return 80

    return 160


def get_ai_response(user_input, on_sentence=None, cancel_event=None):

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
    sentence_buffer = ""
    completed = False

    with requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": True,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.3,
                "num_predict": get_response_limit(user_input),
                "num_ctx": 2048
            }
        },
        stream=True,
        timeout=120
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines(chunk_size=1):

            if cancel_event is not None and cancel_event.is_set():
                print("\nAI response cancelled.")
                return 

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

                if on_sentence is not None:
                    import re
                    sentence_buffer += content

                    while True:
                        match = re.search(
                            r"[.!?](?:\s+|$)",
                            sentence_buffer
                        )

                        if not match:
                            break

                        sentence = sentence_buffer[
                            :match.end()
                        ].strip()

                        sentence_buffer = sentence_buffer[
                            match.end():
                        ]

                        if sentence:
                            on_sentence(sentence)


            if data.get("done"):

                if on_sentence is not None:
                    if sentence_buffer.strip():
                        on_sentence(sentence_buffer.strip())
                    sentence_buffer = ""


                completed = True
                break

    total_time = time.perf_counter() - start_time

    print()

    if cancel_event is not None and cancel_event.is_set():
        print("Cancelled response. Memory not updated.")
        return ""

    if completed and full_response.strip():

        history.append({
            "role": "user",
            "content": user_input
        })

        history.append({
            "role": "assistant",
            "content": full_response.strip()
        })

        history[:] = history[-(MAX_HISTORY_TURNS * 2):]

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

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "tts" / "en_US-lessac-medium.onnx"
OUTPUT_DIR = BASE_DIR / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_FILE = OUTPUT_DIR / "taat_full_voice_reply.wav"

print("Loading Piper voice model...")
voice = PiperVoice.load(str(MODEL_PATH))

def speak(text, cancel_event=None):

    if cancel_event is not None and cancel_event.is_set():
        return False

    start = time.perf_counter()

    with wave.open(str(AUDIO_FILE), "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)

    synthesis_time = time.perf_counter() - start

    print(f"Speech generation: {synthesis_time:.2f} seconds")

    if cancel_event is not None and cancel_event.is_set():
        return False

    print("TAAT is speaking...")

    with wave.open(str(AUDIO_FILE), "rb") as wav_file:

        sample_rate = wav_file.getframerate()
        channels = wav_file.getnchannels()

        if wav_file.getsampwidth() != 2:
            raise ValueError("Expected 16-bit Piper audio.")

        block_frames = max(1, int(sample_rate * 0.02))

        with sd.RawOutputStream(
            samplerate=sample_rate,
            channels=channels,
            dtype="int16",
            blocksize=block_frames,
            latency="low"
        ) as stream:

            while True:

                if cancel_event is not None and cancel_event.is_set():
                    stream.abort()
                    print("Playback interrupted.")
                    return False

                audio = wav_file.readframes(block_frames)

                if not audio:
                    break

                stream.write(audio)

    print("Playback completed.")
    return True


def speak_streaming_response(user_input, cancel_event=None):
    from queue import Queue
    from threading import Thread, Event

    if cancel_event is None:
        cancel_event = Event()

    speech_queue = Queue()
    errors = []
    previous_history = list(history)

    def enqueue_sentence(sentence):
        if not cancel_event.is_set():
            speech_queue.put(sentence)

    def playback_worker():
        while True:
            sentence = speech_queue.get()

            try:
                if sentence is None:
                    return

                if cancel_event.is_set() or errors:
                    continue

                try:
                    speak(sentence, cancel_event=cancel_event)
                except Exception as error:
                    errors.append(error)
                    cancel_event.set()

            finally:
                speech_queue.task_done()

    worker = Thread(
        target=playback_worker,
        daemon=True
    )

    worker.start()

    try:
        answer = get_ai_response(
            user_input,
            on_sentence=enqueue_sentence,
            cancel_event=cancel_event
        )

    except BaseException:
        cancel_event.set()
        raise

    finally:
        speech_queue.put(None)
        worker.join()

        if cancel_event.is_set():
            history[:] = previous_history

    if errors:
        raise RuntimeError(
            f"Speech playback failed: {errors[0]}"
        )

    if cancel_event.is_set():
        print("Pending speech discarded.")
        print("Interrupted response not stored.")
        return ""

    return answer


def main():

    print("\n====================================")
    print("TAAT CARE - FULL VOICE CONVERSATION")
    print("====================================")
    print("Speech recognition: Whisper Base")
    print("AI model:", MODEL_NAME)
    print("Memory: Last 5 conversation turns")
    print("All models loaded successfully.")
    print("Press Ctrl+C to stop.")
    print("====================================")

    try:

        greeting = "Hello! I am TAAT. How can I help you today?"
        print("TAAT:", greeting)
        speak(greeting)

        while True:

            recorded_audio, duration = record_speech()

            print(f"Recording duration: {duration:.2f} seconds")

            try:

                user_input = transcribe_speech(recorded_audio)

                if not user_input:

                    print("No clear speech recognized.")
                    continue

                print("\nYou:", user_input)

                command = user_input.lower().strip(" .!?")
                if command in ("clear", "clear conversation memory"):
                    history.clear()
                    speak("I have cleared our conversation memory.")
                    continue

                start = time.perf_counter()
                answer = get_ai_response(user_input)
                if answer:
                    speak(answer)
                    print(f"Total time including playback: {time.perf_counter() - start:.2f} seconds")
                else:
                    print("No complete answer to speak.")

            except (
                requests.exceptions.RequestException,
                ValueError,
                RuntimeError,
                OSError
            ) as error:

                print(f"\nConversation error: {error}")

    except KeyboardInterrupt:

        print("\nTAAT conversation test stopped.")


if __name__ == "__main__":
    main()
