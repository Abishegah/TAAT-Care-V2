import sounddevice as sd
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

from intelligence.ollama_service import generate_response
from intelligence.conversation_memory import ConversationMemory

print("Loading Whisper...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8",
    local_files_only=True
)

memory = ConversationMemory(max_exchanges=10)

print("TAAT Care Voice Test")
print("Press Enter to speak.")
print("Type exit to close.")

while True:
    command = input("\nPress Enter: ").strip()

    if command.lower() == "exit":
        print("TAAT: Goodbye!")
        break

    print("Speak now! Recording for 10 seconds...")

    audio = sd.rec(
        44100 * 10,
        samplerate=44100,
        channels=1,
        dtype="float32",
        device=1
    )

    sd.wait()

    print("Recognizing your speech...")

    audio = resample_poly(
        audio.flatten(), 160, 441
    )

    segments, info = model.transcribe(
        audio,
        language="en",
        vad_filter=True,
        initial_prompt="TAAT Care is an AI companion robot."
    )

    user_input = " ".join(
        s.text for s in segments
    ).strip()

    if not user_input:
        print("No speech detected. Please try again.")
        continue

    print("You:", user_input)
    print("TAAT is thinking...")

    try:
        reply = generate_response(
            user_input,
            memory.get_messages()
        )

        memory.add_exchange(user_input, reply)

        print("TAAT:", reply)

    except Exception as error:
        print("AI response failed:", error)
