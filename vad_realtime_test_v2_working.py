
import sounddevice as sd
import numpy as np
from scipy.signal import resample_poly
from faster_whisper.vad import get_vad_model

SAMPLE_RATE = 44100
MIC_DEVICE = 1
BLOCK_SIZE = 8820

START_THRESHOLD = 0.75
CONTINUE_THRESHOLD = 0.45

MIN_SPEECH_DURATION = 0.4
SILENCE_DURATION = 1.0

BLOCK_DURATION = BLOCK_SIZE / SAMPLE_RATE

print("Loading Silero VAD...")
model = get_vad_model()

print("\nTAAT Improved Speech Detection V2")
print("Listening... Speak whenever you are ready.")
print("Press Ctrl+C to stop.\n")

history = np.zeros(0, dtype=np.float32)

speaking = False
speech_blocks = 0
silent_blocks = 0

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

                if start_confirmed:
                    speech_blocks += 1
                else:
                    speech_blocks = 0

                if (
                    speech_blocks * BLOCK_DURATION
                    >= MIN_SPEECH_DURATION
                ):
                    speaking = True
                    silent_blocks = 0
                    speech_blocks = 0

                    print("Speech detected!")

            else:

                if speech_continues:
                    silent_blocks = 0
                else:
                    silent_blocks += 1

                if (
                    silent_blocks * BLOCK_DURATION
                    >= SILENCE_DURATION
                ):
                    speaking = False
                    silent_blocks = 0
                    speech_blocks = 0

                    print("Speech ended!")
                    print("Listening again...\n")

except KeyboardInterrupt:
    print("\nVAD V2 test stopped successfully.")
