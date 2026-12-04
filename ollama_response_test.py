
import requests
import time

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

SYSTEM_PROMPT = """
You are TAAT, a friendly AI companion robot.

Your name is TAAT, pronounced like cart.
You are helpful, caring, calm and respectful.

Speak in natural, simple English.
Keep your responses short and conversational.
Avoid unnecessary explanations.
Do not use emojis or Markdown formatting.
Be honest when you do not know something.
"""

print("\nTAAT AI Response Test")
print("Model:", MODEL_NAME)
print("Type 'exit' to stop.\n")

while True:
    try:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("TAAT AI test stopped.")
            break

        if not user_input:
            continue

        print("TAAT is thinking...")

        start_time = time.perf_counter()

        response = requests.post(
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
                "stream": False,
                "options": {
                    "temperature": 0.5,
                    "num_predict": 120,
                    "num_ctx": 2048
                }
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()
        answer = result["message"]["content"].strip()

        elapsed = time.perf_counter() - start_time

        print(f"\nTAAT: {answer}")
        print(f"Response time: {elapsed:.2f} seconds\n")

    except requests.exceptions.RequestException as error:
        print(f"\nConnection or API error: {error}\n")

    except KeyboardInterrupt:
        print("\nTAAT AI test stopped.")
        break
