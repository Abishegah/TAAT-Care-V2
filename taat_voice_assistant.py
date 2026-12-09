import re
from queue import Empty
from threading import Event
from time import monotonic

import requests
from sounddevice import PortAudioError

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


class _VoiceSession:
    def __init__(self, on_event, text_input, stop_event, language_input=None, greeting=None):
        self.on_event = on_event
        self.text_input = text_input
        self.stop_event = stop_event if stop_event is not None else Event()
        self.memory = ConversationMemory(max_exchanges=MAX_HISTORY_TURNS)
        self.language_input = language_input
        self.language = None
        self.greeting = greeting

    def emit(self, kind, value):
        if self.on_event is not None:
            self.on_event(kind, value)

    def _text_pending(self):
        return self.text_input is not None and not self.text_input.empty()

    def _take_text(self):
        if self.text_input is not None:
            try:
                return self.text_input.get_nowait()
            except Empty:
                pass
        return None

    def _playback(self, playing):
        self.emit("playback", playing)

    def _transcribe_conversation(self, recorded_audio):
        if self.language_input is None:
            return transcribe_speech(recorded_audio)

        while True:
            try:
                self.language = self.language_input.get_nowait()
            except Empty:
                return transcribe_speech(recorded_audio, language=self.language)

    def _say(self, text, *, private=False):
        print("TAAT:", "[Name-based greeting]" if private else text)
        self.emit("robot", text)
        if not speak(
            text, cancel_event=self.stop_event, on_playback=self._playback, offline=private
        ):
            if not self.stop_event.is_set():
                self.emit("error", "Speech playback was unavailable.")
        self.stop_event.wait(0.5)

    def wait_for_wake_word(self):
        self.emit("state", "standby")
        print("\nSTANDBY: Say Hey TAAT")

        while not self.stop_event.is_set() and not self._text_pending():
            recorded_audio, duration = record_speech(
                stop_event=self.stop_event, text_pending=self._text_pending
            )
            if recorded_audio is None or self.stop_event.is_set():
                break

            wake_started_at = monotonic() - duration
            text = transcribe_speech(recorded_audio, wake_mode=True)
            if not text:
                continue

            print("Heard:", text)
            if is_wake_phrase(text):
                print("WAKE WORD DETECTED: Hey TAAT")
                return wake_started_at

            print("Wake phrase rejected.")

        return None

    def active_conversation(self, wake_started_at):
        if wake_started_at is not None:
            greeting = self.greeting(wake_started_at) if self.greeting is not None else None
            self._say(greeting or "Hello! I'm TAAT. How can I help you?", private=bool(greeting))

        print("\nACTIVE CONVERSATION MODE")
        while not self.stop_event.is_set():
            user_input = self._take_text()
            if user_input is None:
                recorded_audio, _ = record_speech(
                    timeout=CONVERSATION_TIMEOUT,
                    stop_event=self.stop_event,
                    text_pending=self._text_pending,
                    on_listening=lambda: self.emit("state", "listening"),
                )
                if self.stop_event.is_set():
                    return
                if recorded_audio is None:
                    if self._text_pending():
                        continue
                    print("Conversation timeout. Returning to standby.")
                    return

                user_input = self._transcribe_conversation(recorded_audio)

            if self.stop_event.is_set() or not user_input:
                continue

            print("You:", user_input)
            self.emit("user", user_input)
            command = normalize_command(user_input)

            if command in STANDBY_COMMANDS:
                print("Command recognized: STANDBY")
                self._say("Okay. Call me whenever you need me.")
                return

            if command in CLEAR_MEMORY_COMMANDS:
                print("Command recognized: CLEAR MEMORY")
                self.memory.clear()
                self._say("I have cleared our conversation memory.")
                continue

            self.emit("state", "thinking")
            answer = speak_streaming_response(
                user_input,
                self.memory,
                cancel_event=self.stop_event,
                on_playback=self._playback,
                on_reply=lambda reply: self.emit("robot", reply),
                on_error=lambda message: self.emit("error", message),
            )
            if answer:
                self.stop_event.wait(0.5)
            elif not self.stop_event.is_set():
                self.emit("error", "TAAT did not finish the reply. Please try again.")


def main(*, on_event=None, text_input=None, stop_event=None, language_input=None, greeting=None):
    load_voice_activity_detector()
    load_whisper_model()
    load_piper_voice()
    session = _VoiceSession(on_event, text_input, stop_event, language_input, greeting)
    print("==============================")
    print("TAAT CARE V2 - VOICE ASSISTANT")
    print("==============================")
    print("Wake phrase: Hey TAAT")
    print("Continuous conversation enabled")
    print("Press Ctrl+C to stop")

    try:
        while not session.stop_event.is_set():
            wake_started_at = session.wait_for_wake_word()
            if session.stop_event.is_set():
                break

            try:
                session.active_conversation(wake_started_at)
            except (requests.RequestException, PortAudioError, OSError, RuntimeError, ValueError) as error:
                print(f"Voice turn failed: {error}")
                session.emit("error", "Voice turn failed. Say Hey TAAT to try again.")

    except KeyboardInterrupt:
        print("\nTAAT stopped.")
    finally:
        session.emit("state", "standby")


if __name__ == "__main__":
    main()
