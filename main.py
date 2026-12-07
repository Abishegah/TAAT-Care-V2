import argparse

import requests

from config import APP_NAME, APP_VERSION
from intelligence.ollama_service import (
    check_connection,
    generate_response
)
from intelligence.conversation_memory import ConversationMemory


def main():
    print("=" * 45)
    print(f"{APP_NAME} - Version {APP_VERSION}")
    print("=" * 45)

    try:
        if not check_connection():
            print("Required Ollama model was not found.")
            return

        print("Ollama connected successfully!")

    except requests.RequestException as error:
        print(f"Connection failed: {error}")
        return

    memory = ConversationMemory(max_exchanges=10)

    print("TAAT: Hello! I am TAAT Care.")
    print("Conversation memory is active.")
    print("Type clear to reset conversation memory.")
    print("Type exit to close the application.")

    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() == "exit":
            print("TAAT: Goodbye! Take care.")
            break

        if user_input.lower() == "clear":
            memory.clear()
            print("TAAT: Conversation memory cleared.")
            continue

        if not user_input:
            continue

        print("TAAT is thinking...")

        try:
            reply = generate_response(
                user_input,
                memory.get_messages()
            )

            memory.add_exchange(user_input, reply)

            print(f"TAAT: {reply}")

        except requests.RequestException as error:
            print(f"AI response failed: {error}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=f"Start {APP_NAME}.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--voice",
        action="store_true",
        help="Start voice mode and listen for Hey TAAT.",
    )
    modes.add_argument(
        "--dashboard",
        action="store_true",
        help="Start voice mode with the facial expression dashboard.",
    )
    args = parser.parse_args()
    if args.dashboard:
        from facial_dashboard.dashboard import main as run_dashboard

        run_dashboard(voice=True)
    elif args.voice:
        from taat_voice_assistant import main as run_voice

        run_voice()
    else:
        main()
