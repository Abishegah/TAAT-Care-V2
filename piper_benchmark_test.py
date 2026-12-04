
import time
import wave
from pathlib import Path
from piper import PiperVoice

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR / "models" / "tts"
    / "en_US-lessac-medium.onnx"
)

OUTPUT_DIR = BASE_DIR / "data" / "tts_benchmark"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TEST_SENTENCES = [
    "Hello! I am TAAT.",
    "I am your friendly AI companion. How can I help you today?",
    "Artificial intelligence helps computers understand information, learn patterns, and solve problems.",
    "I am always happy to have a conversation with you.",
    "Thank you for spending your time with me. Have a wonderful day."
]

print("=" * 50)
print("TAAT CARE - PIPER PERFORMANCE BENCHMARK")
print("=" * 50)

print("\nLoading Piper voice model...")

load_start = time.perf_counter()

voice = PiperVoice.load(str(MODEL_PATH))

load_time = time.perf_counter() - load_start

print(f"Model loading time: {load_time:.2f} seconds")
print("Voice model loaded successfully.")

generation_times = []
rtf_values = []

for index, sentence in enumerate(TEST_SENTENCES, 1):

    output_file = OUTPUT_DIR / f"test_{index}.wav"

    print(f"\n--- Test {index} ---")
    print(f"Text: {sentence}")

    start_time = time.perf_counter()

    with wave.open(str(output_file), "wb") as wav_file:
        voice.synthesize_wav(sentence, wav_file)

    generation_time = time.perf_counter() - start_time

    with wave.open(str(output_file), "rb") as wav_file:
        audio_duration = (
            wav_file.getnframes() / wav_file.getframerate()
        )

    rtf = generation_time / audio_duration

    generation_times.append(generation_time)
    rtf_values.append(rtf)

    print(f"Generation time: {generation_time:.2f} seconds")
    print(f"Audio duration: {audio_duration:.2f} seconds")
    print(f"Real-time factor: {rtf:.3f}")
    print(f"Saved: {output_file.name}")

print("\n" + "=" * 50)
print("BENCHMARK SUMMARY")
print("=" * 50)

print(f"Model loading time: {load_time:.2f} seconds")

print(
    f"Average generation time: "
    f"{sum(generation_times) / len(generation_times):.2f} seconds"
)

print(
    f"Average real-time factor: "
    f"{sum(rtf_values) / len(rtf_values):.3f}"
)

print(f"Successful generations: {len(generation_times)}/5")

print("\nBenchmark completed successfully.")
