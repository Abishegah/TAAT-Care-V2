import requests

from config import APP_NAME, APP_VERSION
from intelligence.ollama_service import (
    check_connection,
    generate_response
)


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

    print("TAAT: Hello! I am TAAT Care.")
    print("Type exit to close the application.")

    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() == "exit":
            print("TAAT: Goodbye! Take care.")
            break

        if not user_input:
            continue

        print("TAAT is thinking...")

        try:
            reply = generate_response(user_input)
            print(f"TAAT: {reply}")

        except requests.RequestException as error:
            print(f"AI response failed: {error}")


if __name__ == "__main__":
    main()
