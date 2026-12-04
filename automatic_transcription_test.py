
import sounddevice as sd
import numpy as np

from scipy.signal import resample_poly
from scipy.io.wavfile import write
from faster_whisper import WhisperModel
from faster_whisper.vad import get_vad_model
from collections import deque
from pathlib import Path
from time import perf_counter

# Microphone configuration

SAMPLE_RATE = 44100
MIC_DEVICE = 1
BLOCK_SIZE = 8820

# Voice activity detection configuration

START_THRESHOLD = 0.75
CONTINUE_THRESHOLD = 0.45

MIN_SPEECH_DURATION = 0.4
SILENCE_DURATION = 1.0
MAX_RECORDING_DURATION = 30

BLOCK_DURATION = BLOCK_SIZE / SAMPLE_RATE

OUTPUT_DIR = Path("recordings")
OUTPUT_DIR.mkdir(exist_ok=True)

# Load existing models

print("Loading Silero VAD...")
vad_model = get_vad_model()

print("Loading Whisper...")

whisper_model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8",
    local_files_only=True
)

recording_number = 0


def record_speech():

    history = np.zeros(0, dtype=np.float32)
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

            history = np.concatenate(
                [history, audio]
            )[-16384:]

            padded = np.pad(
                history,
                ((-len(history)) % 512, 0)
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


print("\nTAAT Automatic Transcription Test")
print("All models loaded successfully.")
print("Press Ctrl+C to stop.")

try:

    while True:

        recorded_audio, duration = record_speech()

        # Save recording for testing

        recording_number += 1

        filename = OUTPUT_DIR / (
            f"transcription_{recording_number:03d}.wav"
        )

        while filename.exists():

            recording_number += 1

            filename = OUTPUT_DIR / (
                f"transcription_{recording_number:03d}.wav"
            )

        pcm_audio = (
            np.clip(recorded_audio, -1, 1)
            * 32767
        ).astype(np.int16)

        write(
            str(filename),
            16000,
            pcm_audio
        )

        print(f"Saved: {filename}")
        print(f"Duration: {duration:.2f} seconds")

        # Convert speech into text

        print("Recognizing your speech...")

        start_time = perf_counter()

        try:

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

            elapsed = perf_counter() - start_time

            if user_input:

                print("\nYou:", user_input)

                print(
                    f"Transcription time: {elapsed:.2f} seconds"
                )

            else:

                print("No clear speech recognized.")

        except Exception as error:

            print("Transcription failed:", error)

except KeyboardInterrupt:

    print("\nAutomatic transcription test stopped.")
