from full_voice_conversation_test import speak_streaming_response

import time
import re
import numpy as np
import sounddevice as sd

from scipy.signal import resample_poly
from openwakeword.model import Model

from full_voice_conversation_test import record_speech

from full_voice_conversation_test import (
    transcribe_speech,
    get_ai_response,
    speak,
    history
)

MIC_DEVICE = 1
SAMPLE_RATE = 44100
BLOCK_SIZE = 3528
WAKE_THRESHOLD = 0.5

print("Loading wake word engine...")

wake_model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)


def wait_for_wake_word():
    wake_model.reset()

    print("\nSTANDBY: Say Hey Jarvis")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        device=MIC_DEVICE,
        channels=1,
        dtype="int16"
    ) as stream:

        while True:
            audio, overflowed = stream.read(BLOCK_SIZE)

            if overflowed:
                continue

            audio = resample_poly(
                audio.flatten().astype(np.float32),
                160,
                441
            )

            audio = np.clip(
                audio, -32768, 32767
            ).astype(np.int16)

            predictions = wake_model.predict(audio)

            score = predictions.get("hey_jarvis", 0)

            if score >= WAKE_THRESHOLD:
                print(f"Wake word detected: {score:.2f}")
                return



STANDBY_COMMANDS = {
    "goodbye",
    "bye",
    "bye bye",
    "go to sleep",
    "you can go to sleep",
    "stop listening",
    "stop talking",
    "see you",
    "see you later",
    "talk to you later",
    "return to standby",
    "go back to sleep",
    "that is all for now",
    "thats all for now"
}

CLEAR_MEMORY_COMMANDS = {
    "clear",
    "clear memory",
    "clear conversation memory",
    "clear our conversation memory",
    "clear your conversation memory",
    "forget our conversation",
    "forget this conversation",
    "reset conversation memory",
    "clear our conversation"
}


def normalize_command(text):

    command = text.lower().strip()

    command = re.sub(r"[^a-z0-9\s]", "", command)
    command = re.sub(r"\s+", " ", command).strip()

    command = re.sub(r"\bgood\s+bye\b", "goodbye", command)

    previous = None

    while previous != command:

        previous = command

        command = re.sub(
            r"^(okay|ok|please|hey|taat)\s+",
            "",
            command
        )

        command = re.sub(
            r"\s+(taat|please|now|thanks|thank you)$",
            "",
            command
        )

    return command.strip()


def active_conversation():

    greeting = "Hello! I'm TAAT. How can I help you?"

    print("TAAT:", greeting)
    speak(greeting)
    time.sleep(0.5)

    print("\nACTIVE CONVERSATION MODE")

    while True:

        recorded_audio, duration = record_speech(timeout=30)

        if recorded_audio is None:
            print("Conversation timeout. Returning to standby.")
            return

        user_input = transcribe_speech(recorded_audio)

        if not user_input:
            continue

        print("You:", user_input)

        command = normalize_command(user_input)

        if command in STANDBY_COMMANDS:
            print("Command recognized: STANDBY")
            speak("Okay. Call me whenever you need me.")
            time.sleep(0.5)
            return

        if command in CLEAR_MEMORY_COMMANDS:
            print("Command recognized: CLEAR MEMORY")
            history.clear()
            speak("I have cleared our conversation memory.")
            time.sleep(0.5)
            continue

        answer = speak_streaming_response(user_input)

        if answer:
            time.sleep(0.5)


def main():

    print("==============================")
    print("TAAT CARE V2 - VOICE ASSISTANT")
    print("==============================")
    print("Temporary wake word: Hey Jarvis")
    print("Continuous conversation enabled")
    print("Press Ctrl+C to stop")

    try:
        while True:
            wait_for_wake_word()
            active_conversation()

    except KeyboardInterrupt:
        print("\nTAAT stopped.")


if __name__ == "__main__":
    main()
