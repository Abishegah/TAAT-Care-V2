"""Play streamed sentences in order and retain completed voice turns."""

from queue import Queue
from threading import Event, Thread

from intelligence.voice_response import stream_voice_response
from speech.synthesis import speak


class _TurnCancellation:
    """Cancel a failed turn locally while also honoring session shutdown."""

    def __init__(self, external):
        self.local = Event()
        self.external = external

    def is_set(self):
        return self.local.is_set() or (self.external is not None and self.external.is_set())

    def set(self):
        self.local.set()


def speak_streaming_response(
    user_input, memory, cancel_event=None, *, on_playback=None, on_reply=None, on_error=None
):
    cancel_event = _TurnCancellation(cancel_event)

    speech_queue = Queue()
    errors = []

    def enqueue_sentence(sentence):
        if not cancel_event.is_set():
            speech_queue.put(sentence)

    def playback_worker():
        while True:
            sentence = speech_queue.get()
            if sentence is None:
                return

            if cancel_event.is_set():
                continue

            try:
                played = speak(sentence, cancel_event=cancel_event, on_playback=on_playback)
                if played is False and not cancel_event.is_set() and on_error is not None:
                    on_error("Speech was unavailable for part of the reply.")
            except Exception as error:
                errors.append(error)
                cancel_event.set()

    worker = Thread(target=playback_worker, daemon=True)
    worker.start()
    try:
        answer = stream_voice_response(
            user_input,
            memory.get_messages(),
            on_sentence=enqueue_sentence,
            cancel_event=cancel_event,
        )
        if answer and not cancel_event.is_set() and on_reply is not None:
            on_reply(answer)
    except BaseException:
        cancel_event.set()
        raise
    finally:
        speech_queue.put(None)
        worker.join()

    if errors:
        raise RuntimeError(f"Speech playback failed: {errors[0]}") from errors[0]

    if cancel_event.is_set():
        print("Pending speech discarded.")
        print("Interrupted response not stored.")
        return ""

    if answer:
        memory.add_exchange(user_input, answer)
    else:
        print("Incomplete response. Memory not updated.")

    print(f"Stored conversation turns: {memory.count()}")
    return answer
