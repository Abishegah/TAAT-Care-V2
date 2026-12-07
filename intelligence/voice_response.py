"""Stream Ollama replies with the multilingual prototype's voice settings."""

import json
import re
import time

import requests

from config import DATA_DIR, OLLAMA_BASE_URL, OLLAMA_KEEP_ALIVE, OLLAMA_MODEL


SYSTEM_PROMPT = """
You are TAAT, a friendly AI companion robot.
Your name is TAAT, pronounced to rhyme with cart.

Be caring, calm, helpful and respectful.
Automatically respond in the user's language. Support English, Tamil and Sinhala. Use natural language and the correct native script. Follow explicit language switching requests.

Respond naturally according to the user's needs. Keep casual replies short. Give detailed explanations when requested. When telling stories, provide a coherent beginning, middle and ending. Avoid unnecessary grammar corrections. Never invent facts or claim unavailable abilities.

Use previous conversation messages to understand
follow-up questions.
Remember facts explicitly shared by the user.
Do not invent personal information.

When asked what you remember, report only facts
actually provided by the user.

If information is unavailable, say you do not know.

Do not use emojis or Markdown formatting.

Do not claim to perform physical actions,
set reminders or control devices unless
those capabilities are available.
"""


def _response_limit(user_input):
    text = user_input.lower()
    if any(phrase in text for phrase in (
        "story", "whole story", "full story", "don't summarize", "do not summarize"
    )):
        return 700

    if any(phrase in text for phrase in (
        "in detail", "explain", "step by step", "tell me more", "elaborate", "continue"
    )):
        return 350

    words = text.split()
    if len(words) <= 4 and any(word in words for word in ("hello", "hi", "hey", "thanks")):
        return 80

    return 160


def _load_tamil_examples():
    dataset_path = DATA_DIR / "tamil_conversations.json"
    try:
        examples = json.loads(dataset_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return []

    if not isinstance(examples, list):
        return []

    return [
        example for example in examples[:4]
        if isinstance(example, dict)
        and all(
            isinstance(example.get(role), str) and example[role].strip()
            for role in ("user", "assistant")
        )
    ]


def _build_messages(user_input, history):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if any("\u0b80" <= char <= "\u0bff" for char in user_input):
        messages[0]["content"] += (
            "\nRespond directly in natural conversational Tamil. "
            "Understand Sri Lankan Tamil expressions. "
            "Do not translate an English response. "
            "Avoid unnecessarily formal language. "
            "Complete every sentence. "
        )
        examples = _load_tamil_examples()
        if examples:
            messages[0]["content"] += (
                "Use the following examples as style guidance, "
                "not as fixed answers."
            )
            print("Tamil conversation guidance enabled.")
        else:
            print("Tamil conversation guidance enabled without local examples.")

        for example in examples:
            messages.append({"role": "user", "content": example["user"]})
            messages.append({"role": "assistant", "content": example["assistant"]})
    messages.extend(history)
    messages.append({"role": "user", "content": user_input})
    return messages


def stream_voice_response(user_input, history, on_sentence, cancel_event):
    if cancel_event.is_set():
        return ""

    messages = _build_messages(user_input, history)
    print("TAAT is thinking...")
    start_time = time.perf_counter()
    first_token_time = None
    full_response = ""
    sentence_buffer = ""
    completed = False

    with requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": True,
            "keep_alive": OLLAMA_KEEP_ALIVE,
            "options": {
                "temperature": 0.3,
                "num_predict": _response_limit(user_input),
                "num_ctx": 2048,
            },
        },
        stream=True,
        timeout=120,
    ) as response:
        response.raise_for_status()
        for line in response.iter_lines(chunk_size=1):
            if cancel_event.is_set():
                print("\nAI response cancelled.")
                return ""

            if not line:
                continue

            data = json.loads(line)
            if "error" in data:
                raise RuntimeError(data["error"])

            content = data.get("message", {}).get("content", "")
            if content:
                if first_token_time is None:
                    first_token_time = time.perf_counter() - start_time
                    print("\nTAAT: ", end="", flush=True)

                print(content, end="", flush=True)
                full_response += content
                sentence_buffer += content
                while match := re.search(r"[.!?](?:\s+|$)", sentence_buffer):
                    sentence = sentence_buffer[:match.end()].strip()
                    sentence_buffer = sentence_buffer[match.end():]
                    if sentence:
                        on_sentence(sentence)

            if data.get("done"):
                if sentence_buffer.strip():
                    on_sentence(sentence_buffer.strip())
                completed = True
                break

    print()
    if first_token_time is not None:
        print(f"First token time: {first_token_time:.2f} seconds")
    print(f"Total AI response time: {time.perf_counter() - start_time:.2f} seconds")
    return full_response.strip() if completed else ""
