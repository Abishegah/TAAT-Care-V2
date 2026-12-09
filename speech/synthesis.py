"""Synthesize offline English or online Sri Lankan Tamil and play the reply."""

import asyncio
from functools import cache
import time
import wave

from piper import PiperVoice
import sounddevice as sd

from config import (
    DATA_DIR,
    PIPER_MODEL_PATH,
    TAMIL_TTS_RATE,
    TAMIL_TTS_VOICE,
    TAMIL_TTS_VOLUME,
)


AUDIO_FILE = DATA_DIR / "taat_full_voice_reply.wav"
TAMIL_MP3_FILE = DATA_DIR / "taat_tamil_reply.mp3"


@cache
def load_piper_voice():
    print("Loading Piper voice model...")
    return PiperVoice.load(str(PIPER_MODEL_PATH))


async def _generate_tamil_audio(text):
    import edge_tts

    communicate = edge_tts.Communicate(
        text=text,
        voice=TAMIL_TTS_VOICE,
        rate=TAMIL_TTS_RATE,
        volume=TAMIL_TTS_VOLUME,
    )
    await asyncio.wait_for(communicate.save(str(TAMIL_MP3_FILE)), timeout=20)


def _write_tamil_wav(text, cancel_event):
    import miniaudio

    asyncio.run(_generate_tamil_audio(text))
    if cancel_event is not None and cancel_event.is_set():
        return False

    decoded = miniaudio.decode_file(
        str(TAMIL_MP3_FILE),
        output_format=miniaudio.SampleFormat.SIGNED16,
        nchannels=1,
        sample_rate=24000,
    )
    with wave.open(str(AUDIO_FILE), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(24000)
        wav_file.writeframes(decoded.samples.tobytes())
    return True


def speak(text, cancel_event=None, *, on_playback=None, offline=False):
    if cancel_event is not None and cancel_event.is_set():
        return False

    start = time.perf_counter()
    if not offline and any("\u0B80" <= char <= "\u0BFF" for char in text):
        print("Voice engine: Sri Lankan Tamil - Saranya")
        try:
            if not _write_tamil_wav(text, cancel_event):
                return False
        except Exception as error:
            print(f"Tamil speech generation failed: {error}")
            return False
    else:
        print("Voice engine: English - Piper")
        voice = load_piper_voice()
        with wave.open(str(AUDIO_FILE), "wb") as wav_file:
            voice.synthesize_wav(text, wav_file)

    print(f"Speech generation: {time.perf_counter() - start:.2f} seconds")
    if cancel_event is not None and cancel_event.is_set():
        return False

    playing = False
    with wave.open(str(AUDIO_FILE), "rb") as wav_file:
        sample_rate = wav_file.getframerate()
        if wav_file.getsampwidth() != 2:
            raise ValueError("Expected 16-bit WAV audio.")

        block_frames = max(1, int(sample_rate * 0.02))
        try:
            with sd.RawOutputStream(
                samplerate=sample_rate,
                channels=wav_file.getnchannels(),
                dtype="int16",
                blocksize=block_frames,
                latency="low",
            ) as stream:
                while True:
                    if cancel_event is not None and cancel_event.is_set():
                        stream.abort()
                        print("Playback interrupted.")
                        return False

                    audio = wav_file.readframes(block_frames)
                    if not audio:
                        break

                    if not playing:
                        playing = True
                        print("TAAT is speaking...")
                        if on_playback is not None:
                            on_playback(True)
                    stream.write(audio)
        finally:
            if playing and on_playback is not None:
                on_playback(False)

    print("Playback completed.")
    return True
