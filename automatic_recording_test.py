
import sounddevice as sd
import numpy as np
from scipy.signal import resample_poly
from scipy.io.wavfile import write
from faster_whisper.vad import get_vad_model
from collections import deque
from pathlib import Path

SAMPLE_RATE = 44100
MIC_DEVICE = 1
BLOCK_SIZE = 8820

START_THRESHOLD = 0.75
CONTINUE_THRESHOLD = 0.45

MIN_SPEECH_DURATION = 0.4
SILENCE_DURATION = 1.0
MAX_RECORDING_DURATION = 30

BLOCK_DURATION = BLOCK_SIZE / SAMPLE_RATE

OUTPUT_DIR = Path("recordings")
OUTPUT_DIR.mkdir(exist_ok=True)

print("Loading Silero VAD...")
model = get_vad_model()

history = np.zeros(0, dtype=np.float32)
pre_buffer = deque(maxlen=5)

recording = []
speaking = False
speech_blocks = 0
silent_blocks = 0
recording_number = 0

print("\nTAAT Automatic Recording Test")
print("Listening... Speak naturally.")
print("Press Ctrl+C to stop.\n")

try:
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

            probabilities = model(padded)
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

                    recorded_audio = (
                        np.clip(recorded_audio, -1, 1)
                        * 32767
                    ).astype(np.int16)

                    recording_number += 1

                    filename = OUTPUT_DIR / (
                        f"speech_{recording_number:03d}.wav"
                    )

                    while filename.exists():
                        recording_number += 1
                        filename = OUTPUT_DIR / (
                            f"speech_{recording_number:03d}.wav"
                        )

                    write(
                        str(filename),
                        16000,
                        recorded_audio
                    )

                    print("Recording completed!")
                    print(f"Saved: {filename}")
                    print(f"Duration: {duration:.2f} seconds")
                    print("Listening again...\n")

                    speaking = False
                    recording = []
                    silent_blocks = 0
                    speech_blocks = 0
                    pre_buffer.clear()
                    history = np.zeros(
                        0, dtype=np.float32
                    )

except KeyboardInterrupt:
    print("\nAutomatic recording test stopped.")
