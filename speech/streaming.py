"""Play streamed sentences in order and retain completed voice turns."""

from queue import Queue
from threading import Event, Thread

from intelligence.voice_response import stream_voice_response
from speech.synthesis import speak


def speak_streaming_response(user_input, memory, cancel_event=None):
    if cancel_event is None:
        cancel_event = Event()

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
                speak(sentence, cancel_event=cancel_event)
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
