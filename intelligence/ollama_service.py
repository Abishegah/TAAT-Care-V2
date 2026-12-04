import requests

from config import OLLAMA_BASE_URL, OLLAMA_MODEL


def check_connection():
    response = requests.get(
        f"{OLLAMA_BASE_URL}/api/tags",
        timeout=10
    )

    response.raise_for_status()

    models = response.json().get("models", [])

    return any(
        model.get("name") == OLLAMA_MODEL
        for model in models
    )


def generate_response(user_message, history=None):

    messages = [
        {
            "role": "system",
            "content": (
                "You are TAAT Care, a friendly AI assistant. "
                "Be respectful, helpful and concise. "
                "Reply in the user's language when possible. "
                "Use previous conversation messages when relevant. "
                "Do not invent personal information. "
                "Do not claim to control physical hardware."
            )
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False
    }

    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    return response.json()["message"]["content"]
