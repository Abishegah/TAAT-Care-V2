import argparse

import requests

from config import APP_NAME, APP_VERSION
from intelligence.ollama_service import (
    check_connection,
    generate_response
)
from intelligence.conversation_memory import ConversationMemory


def dashboard_size(value):
    try:
        width, height = map(int, value.lower().split("x"))
        if width <= 0 or height <= 0:
            raise ValueError
    except ValueError as error:
        raise argparse.ArgumentTypeError("use a size like 480x320") from error
    return width, height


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
    parser.add_argument(
        "--dashboard-size", type=dashboard_size, metavar="WIDTHxHEIGHT",
        help="Set the dashboard test window size, for example 480x320.",
    )
    parser.add_argument("--fullscreen", action="store_true", help="Start the dashboard fullscreen.")
    parser.add_argument("--face-only", action="store_true", help="Start with only the robot face visible.")
    parser.add_argument(
        "--vision", nargs="?", const=0, type=int, metavar="CAMERA",
        help="Enable the optional camera and enrolled-face greetings (default camera: 0).",
    )
    parser.add_argument(
        "--vision-backend", choices=("opencv", "picamera2"),
        help="Use picamera2 for a Raspberry Pi CSI Camera Module.",
    )
    parser.add_argument(
        "--vision-diagnostics", metavar="NEW_JSONL_FILE",
        help="Record anonymous camera and greeting timing and scores to a new file.",
    )
    args = parser.parse_args()
    if args.vision is not None and (not args.dashboard or args.vision < 0):
        parser.error("--vision requires --dashboard and a nonnegative camera index")
    if args.vision_backend is not None and args.vision is None:
        parser.error("--vision-backend requires --vision")
    if args.vision_diagnostics is not None and args.vision is None:
        parser.error("--vision-diagnostics requires --vision")
    if not args.dashboard and (args.dashboard_size or args.fullscreen or args.face_only):
        parser.error("display options require --dashboard")
    if args.dashboard:
        from contextlib import ExitStack
        from facial_dashboard.dashboard import main as run_dashboard

        with ExitStack() as stack:
            vision_trace = None
            if args.vision_diagnostics is not None:
                from vision.integrated_diagnostics import VisionTrace

                try:
                    stream = stack.enter_context(open(args.vision_diagnostics, "x", encoding="utf-8"))
                except OSError as error:
                    parser.error(f"cannot open a new vision diagnostics file: {error.strerror}")
                vision_trace = VisionTrace(stream)
            run_dashboard(
                voice=True, size=args.dashboard_size,
                fullscreen=args.fullscreen, face_only=args.face_only,
                camera_index=args.vision,
                camera_backend=args.vision_backend or "opencv",
                vision_trace=vision_trace,
            )
    elif args.voice:
        from taat_voice_assistant import main as run_voice

        run_voice()
    else:
        main()
