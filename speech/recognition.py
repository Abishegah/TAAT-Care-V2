"""Transcribe conversation audio and recognize the English wake phrase."""

from functools import cache
import os
import time

from faster_whisper import WhisperModel

from config import WHISPER_COMPUTE_TYPE, WHISPER_DEVICE, WHISPER_MODEL


@cache
def load_whisper_model():
    print(f"Loading Whisper {WHISPER_MODEL}...")
    return WhisperModel(
        WHISPER_MODEL,
        device=WHISPER_DEVICE,
        compute_type=WHISPER_COMPUTE_TYPE,
        local_files_only=True,
    )


def transcribe_speech(recorded_audio, *, wake_mode=False, language=None):
    whisper_model = load_whisper_model()
    if language is None:
        language = os.getenv("TAAT_STT_LANGUAGE", "auto")

    initial_prompt = None
    if wake_mode:
        language = "en"
        initial_prompt = "Hey TAAT. TAAT is a robot name."
    elif language == "auto":
        language = None

    print("Recognizing your speech...")
    start_time = time.perf_counter()
    segments, info = whisper_model.transcribe(
        recorded_audio,
        language=language,
        task="transcribe",
        beam_size=5,
        vad_filter=True,
        initial_prompt=initial_prompt,
        condition_on_previous_text=False,
    )

    user_input = " ".join(segment.text for segment in segments).strip()
    if language is None:
        print(f"Detected language: {info.language}")
        print(f"Language confidence: {info.language_probability:.2%}")
    else:
        print(f"Recognition language (selected): {language}")
    print(f"Transcription time: {time.perf_counter() - start_time:.2f} seconds")
    return user_input
