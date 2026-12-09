import re
import time

from audio.recording import load_voice_activity_detector, record_speech
from config import CONVERSATION_TIMEOUT, MAX_HISTORY_TURNS
from intelligence.conversation_memory import ConversationMemory
from speech.recognition import load_whisper_model, transcribe_speech
from speech.streaming import speak_streaming_response
from speech.synthesis import load_piper_voice, speak

WAKE_PHRASES = {
    "hey taat",
    "hey tart",
    "hey tat",
    "hey taught"
}


def is_wake_phrase(text):
    words = re.sub(r"[^a-z0-9\s]", " ", text.lower()).split()
    return bool(words) and len(words) % 2 == 0 and all(
        " ".join(words[index:index + 2]) in WAKE_PHRASES
        for index in range(0, len(words), 2)
    )


def wait_for_wake_word():

    print("\nSTANDBY: Say Hey TAAT")

    while True:

        recorded_audio, _ = record_speech(
            timeout=None
        )

        if recorded_audio is None:
            continue

        text = transcribe_speech(recorded_audio, wake_mode=True)

        if not text:
            continue

        print("Heard:", text)

        if is_wake_phrase(text):
            print("WAKE WORD DETECTED: Hey TAAT")
            return

        print("Wake phrase rejected.")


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


def active_conversation(memory):

    greeting = "Hello! I'm TAAT. How can I help you?"

    print("TAAT:", greeting)
    speak(greeting)
    time.sleep(0.5)

    print("\nACTIVE CONVERSATION MODE")

    while True:

        recorded_audio, _ = record_speech(timeout=CONVERSATION_TIMEOUT)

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
            memory.clear()
            speak("I have cleared our conversation memory.")
            time.sleep(0.5)
            continue

        answer = speak_streaming_response(user_input, memory)

        if answer:
            time.sleep(0.5)


def main():
    load_voice_activity_detector()
    load_whisper_model()
    load_piper_voice()
    memory = ConversationMemory(max_exchanges=MAX_HISTORY_TURNS)
    print("==============================")
    print("TAAT CARE V2 - VOICE ASSISTANT")
    print("==============================")
    print("Wake phrase: Hey TAAT")
    print("Continuous conversation enabled")
    print("Press Ctrl+C to stop")

    try:
        while True:
            wait_for_wake_word()
            active_conversation(memory)

    except KeyboardInterrupt:
        print("\nTAAT stopped.")


if __name__ == "__main__":
    main()
