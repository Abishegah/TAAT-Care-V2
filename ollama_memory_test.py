
import requests
import json
import time

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

MAX_HISTORY_TURNS = 5

SYSTEM_PROMPT = """
You are TAAT, a friendly AI companion robot.
Your name is TAAT, pronounced to rhyme with cart.

Be caring, calm, helpful and respectful.
Speak in simple, natural English.

Usually respond in one or two short sentences.
Remember relevant information from the conversation.
Use previous messages to understand follow-up questions.

Do not invent personal information about the user.
Do not use emojis or Markdown formatting.

You can answer questions and have conversations.
Do not claim to set reminders, manage calendars,
perform physical actions or control devices unless
those capabilities are explicitly available.

Be honest when you do not know something.
"""

history = []

print("\nTAAT Conversation Memory Test")
print("Model:", MODEL_NAME)
print("Memory: Last 5 completed conversation turns")
print("Type 'clear' to reset memory.")
print("Type 'exit' to stop.\n")

while True:
    try:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("TAAT memory test stopped.")
            break

        if user_input.lower() == "clear":
            history.clear()
            print("Conversation memory cleared.\n")
            continue

        if not user_input:
            continue

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ] + history + [
            {
                "role": "user",
                "content": user_input
            }
        ]

        print("TAAT is thinking...")

        start_time = time.perf_counter()
        first_token_time = None
        full_response = ""
        completed = False

        with requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "stream": True,
                "keep_alive": "10m",
                "options": {
                    "temperature": 0.5,
                    "num_predict": 80,
                    "num_ctx": 2048
                }
            },
            stream=True,
            timeout=120
        ) as response:

            response.raise_for_status()

            for line in response.iter_lines(chunk_size=1):

                if not line:
                    continue

                data = json.loads(line)

                if "error" in data:
                    raise RuntimeError(data["error"])

                content = data.get(
                    "message", {}
                ).get("content", "")

                if content:

                    if first_token_time is None:
                        first_token_time = (
                            time.perf_counter() - start_time
                        )
                        print("\nTAAT: ", end="", flush=True)

                    print(content, end="", flush=True)
                    full_response += content

                if data.get("done"):
                    completed = True
                    break

        total_time = time.perf_counter() - start_time

        print()

        if completed and full_response.strip():

            history.append({
                "role": "user",
                "content": user_input
            })

            history.append({
                "role": "assistant",
                "content": full_response.strip()
            })

            history = history[-(MAX_HISTORY_TURNS * 2):]

        else:
            print("Incomplete response. Memory not updated.")

        if first_token_time is not None:
            print(
                f"First token time: "
                f"{first_token_time:.2f} seconds"
            )

        print(f"Total response time: {total_time:.2f} seconds")
        print(f"Stored conversation turns: {len(history) // 2}")
        print()

    except (
        requests.exceptions.RequestException,
        ValueError,
        RuntimeError
    ) as error:
        print(f"\nError: {error}\n")

    except KeyboardInterrupt:
        print("\nTAAT memory test stopped.")
        break
