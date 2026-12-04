
import sounddevice as sd
import numpy as np
from scipy.signal import resample_poly
from openwakeword.model import Model

MIC_DEVICE = 1
SAMPLE_RATE = 44100
BLOCK_SIZE = 3528
THRESHOLD = 0.5

print("Loading wake word model...")

model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)

print("Wake word engine ready.")
print("Say: Hey Jarvis")
print("Press Ctrl+C to stop.")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        device=MIC_DEVICE,
        channels=1,
        dtype="float32"
    ) as stream:

        while True:
            audio, overflowed = stream.read(BLOCK_SIZE)

            audio = resample_poly(
                audio.flatten(), 160, 441
            )

            audio = (
                np.clip(audio, -1, 1) * 32767
            ).astype(np.int16)

            predictions = model.predict(audio)

            for name, score in predictions.items():
                if score >= THRESHOLD:
                    print(
                        f"Wake word detected! "
                        f"{name}: {score:.2f}"
                    )
                    model.reset()

except KeyboardInterrupt:
    print("\nWake word test stopped.")
