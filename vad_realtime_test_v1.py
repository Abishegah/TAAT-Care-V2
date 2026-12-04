
import sounddevice as sd
import numpy as np
from scipy.signal import resample_poly
from faster_whisper.vad import get_vad_model

SAMPLE_RATE = 44100
MIC_DEVICE = 1
BLOCK_SIZE = 8820

SPEECH_THRESHOLD = 0.5
SILENCE_DURATION = 1.0

print("Loading Silero VAD...")
model = get_vad_model()

print("TAAT Real-Time Speech Detection")
print("Listening... Speak whenever you are ready.")
print("Press Ctrl+C to stop.")

history = np.zeros(0, dtype=np.float32)
speaking = False
silent_time = 0.0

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

            probability = float(
                np.max(probabilities[-6:])
            )

            if probability >= SPEECH_THRESHOLD:
                silent_time = 0.0

                if not speaking:
                    speaking = True
                    print("Speech detected!")

            elif speaking:
                silent_time += BLOCK_SIZE / SAMPLE_RATE

                if silent_time >= SILENCE_DURATION:
                    speaking = False
                    silent_time = 0.0

                    print("Speech ended!")
                    print("Listening again...")

except KeyboardInterrupt:
    print("\nVAD test stopped successfully.")
