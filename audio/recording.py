"""Record one utterance using the voice prototype's speech detection."""

from collections import deque
from functools import cache
import time

import numpy as np
import sounddevice as sd
from faster_whisper.vad import get_vad_model
from scipy.signal import resample_poly

from config import BLOCK_SIZE, MIC_DEVICE, SAMPLE_RATE


BLOCK_DURATION = BLOCK_SIZE / SAMPLE_RATE
ENERGY_THRESHOLD_DBFS = -43.0
START_THRESHOLD = 0.75
CONTINUE_THRESHOLD = 0.45
MIN_SPEECH_DURATION = 0.4
SILENCE_DURATION = 1.0
MAX_RECORDING_DURATION = 30


@cache
def load_voice_activity_detector():
    print("Loading Silero VAD...")
    return get_vad_model()


def record_speech(timeout=None, *, stop_event=None, text_pending=None, on_listening=None):
    vad_model = load_voice_activity_detector()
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
        blocksize=BLOCK_SIZE,
    ) as stream:
        if on_listening is not None:
            on_listening()

        while True:
            if stop_event is not None and stop_event.is_set():
                return None, 0.0
            if not speaking and text_pending is not None and text_pending():
                return None, 0.0
            if not speaking and timeout is not None:
                if time.monotonic() - wait_started >= timeout:
                    return None, 0.0

            audio, overflowed = stream.read(BLOCK_SIZE)
            if overflowed:
                print("Audio input overflow detected.")

            audio = resample_poly(
                audio.flatten(), 16000, SAMPLE_RATE
            ).astype(np.float32)
            audio_history = np.concatenate([audio_history, audio])[-16384:]
            padded = np.pad(audio_history, ((-len(audio_history)) % 512, 0))

            rms = float(np.sqrt(np.mean(audio ** 2)))
            energy_dbfs = 20 * np.log10(max(rms, 1e-10))
            recent = vad_model(padded)[-6:]
            start_confirmed = (
                energy_dbfs >= ENERGY_THRESHOLD_DBFS
                and np.count_nonzero(recent >= START_THRESHOLD) >= 4
            )
            speech_continues = np.count_nonzero(recent >= CONTINUE_THRESHOLD) >= 2

            if not speaking:
                pre_buffer.append(audio.copy())
                if start_confirmed:
                    speech_blocks += 1
                else:
                    speech_blocks = 0

                if speech_blocks * BLOCK_DURATION >= MIN_SPEECH_DURATION:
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

                duration = len(recording) * BLOCK_DURATION
                if (
                    silent_blocks * BLOCK_DURATION >= SILENCE_DURATION
                    or duration >= MAX_RECORDING_DURATION
                ):
                    print("Recording completed!")
                    return np.concatenate(recording), duration
