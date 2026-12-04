
import requests
import json
import time

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

SYSTEM_PROMPT = """
You are TAAT, a friendly AI companion robot.
Your name is TAAT, pronounced to rhyme with cart.

Be caring, calm, helpful and respectful.
Speak in simple, natural English.

Usually respond in one or two short sentences.
Do not use emojis or Markdown formatting.

You can answer questions and have conversations.
Do not claim to perform physical actions, set
reminders, manage calendars or control devices
unless those capabilities are explicitly available.

Be honest when you do not know something.
"""

print("\nTAAT Streaming Response Test")
print("Model:", MODEL_NAME)
print("Type 'exit' to stop.\n")

while True:
    try:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("TAAT streaming test stopped.")
            break

        if not user_input:
            continue

        print("TAAT is thinking...")

        start_time = time.perf_counter()
        first_token_time = None
        completed = False

        with requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": user_input
                    }
                ],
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

                if data.get("done"):
                    completed = True
                    break

        total_time = time.perf_counter() - start_time

        print()

        if first_token_time is not None:
            print(
                f"First token time: "
                f"{first_token_time:.2f} seconds"
            )
        else:
            print("No response content received.")

        print(f"Total response time: {total_time:.2f} seconds")

        if not completed:
            print("Warning: Response stream ended early.")

        print()

    except (
        requests.exceptions.RequestException,
        ValueError,
        RuntimeError
    ) as error:
        print(f"\nError: {error}\n")

    except KeyboardInterrupt:
        print("\nTAAT streaming test stopped.")
        break
