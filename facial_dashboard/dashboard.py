
import tkinter as tk
from queue import Empty, SimpleQueue
from threading import Event, Thread
from tkinter import ttk

if __package__:
    from .conversation_panel import ConversationPanel
else:
    from conversation_panel import ConversationPanel

BG_COLOR = "#0B1423"
FACE_COLOR = "#56E5FA"
PANEL_COLOR = "#152438"


class RobotFace(tk.Canvas):

    def __init__(self, parent):

        super().__init__(
            parent,
            width=400,
            height=360,
            bg=BG_COLOR,
            highlightthickness=0
        )

        self.current_state = "standby"

        self.eye_offset = 0
        self.target_offset = 0
        self.eyes_closed = False

        self.positions = [0, -20, 0, 20]
        self.position_index = 0

        self.mouth_frame = 0
        self.mouth_sizes = [3, 10, 18, 8, 14, 5]

        # Robot eyes
        self.left_eye = self.create_oval(
            85, 80, 155, 180,
            fill=FACE_COLOR,
            outline=""
        )

        self.right_eye = self.create_oval(
            245, 80, 315, 180,
            fill=FACE_COLOR,
            outline=""
        )

        # Status text
        self.status_text = self.create_text(
            200, 320,
            text="STANDBY",
            fill=FACE_COLOR,
            font=("Arial", 16, "bold")
        )

        self.set_expression("standby")

        # Start animations
        self.after(3000, self.blink)
        self.after(20, self.animate_eyes)
        self.after(1000, self.change_direction)
        self.after(120, self.animate_mouth)

    # Update eye positions
    def update_eyes(self):

        if self.current_state == "listening":
            top, bottom = 65, 195
            offset = 0

        elif self.current_state == "thinking":
            top, bottom = 55, 155
            offset = 15

        else:
            top, bottom = 80, 180
            offset = self.eye_offset

        if self.eyes_closed:
            center = (top + bottom) / 2
            top = center - 3
            bottom = center + 3

        self.coords(
            self.left_eye,
            85 + offset, top,
            155 + offset, bottom
        )

        self.coords(
            self.right_eye,
            245 + offset, top,
            315 + offset, bottom
        )

    # Change robot expression
    def set_expression(self, state):

        if state not in (
            "standby",
            "listening",
            "thinking",
            "speaking"
        ):
            return

        self.current_state = state
        self.mouth_frame = 0

        self.delete("expression")

        if state == "standby":

            self.create_arc(
                155, 205, 245, 260,
                start=180,
                extent=180,
                style=tk.ARC,
                outline=FACE_COLOR,
                width=5,
                tags="expression"
            )

        elif state == "listening":

            self.create_oval(
                185, 220, 215, 250,
                outline=FACE_COLOR,
                width=4,
                tags="expression"
            )

            self.create_arc(
                35, 80, 75, 180,
                start=90,
                extent=180,
                style=tk.ARC,
                outline=FACE_COLOR,
                width=3,
                tags="expression"
            )

            self.create_arc(
                325, 80, 365, 180,
                start=270,
                extent=180,
                style=tk.ARC,
                outline=FACE_COLOR,
                width=3,
                tags="expression"
            )

        elif state == "thinking":

            for x in [175, 200, 225]:

                self.create_oval(
                    x - 5, 230,
                    x + 5, 240,
                    fill=FACE_COLOR,
                    outline="",
                    tags="expression"
                )

        elif state == "speaking":

            self.create_oval(
                175, 232, 225, 238,
                outline=FACE_COLOR,
                width=4,
                tags=("expression", "speaking_mouth")
            )

        self.itemconfig(
            self.status_text,
            text=state.upper()
        )

        self.update_eyes()

    # Eye blinking
    def blink(self):

        self.eyes_closed = True
        self.update_eyes()

        self.after(150, self.open_eyes)

    def open_eyes(self):

        self.eyes_closed = False
        self.update_eyes()

        self.after(3000, self.blink)

    # Smooth eye movement
    def animate_eyes(self):

        if self.eye_offset < self.target_offset:

            self.eye_offset = min(
                self.eye_offset + 1,
                self.target_offset
            )

        elif self.eye_offset > self.target_offset:

            self.eye_offset = max(
                self.eye_offset - 1,
                self.target_offset
            )

        self.update_eyes()

        self.after(20, self.animate_eyes)

    def change_direction(self):

        self.target_offset = self.positions[
            self.position_index
        ]

        self.position_index = (
            self.position_index + 1
        ) % len(self.positions)

        self.after(2000, self.change_direction)

    # Speaking animation
    def animate_mouth(self):

        if self.current_state == "speaking":

            size = self.mouth_sizes[
                self.mouth_frame
            ]

            self.coords(
                "speaking_mouth",
                175, 235 - size,
                225, 235 + size
            )

            self.mouth_frame = (
                self.mouth_frame + 1
            ) % len(self.mouth_sizes)

        self.after(120, self.animate_mouth)


def main(*, voice=False):

    root = tk.Tk()
    root.title("TAAT Care - Interactive Dashboard")
    root.geometry("800x480")
    root.configure(bg=BG_COLOR)

    # Dashboard heading
    heading = tk.Label(
        root,
        text="TAAT CARE",
        bg=BG_COLOR,
        fg=FACE_COLOR,
        font=("Arial", 22, "bold")
    )

    heading.pack(pady=(8, 0))

    subtitle = tk.Label(
        root,
        text="AI Companion Robot",
        bg=BG_COLOR,
        fg="#94A3B8",
        font=("Arial", 10)
    )

    subtitle.pack()

    # Main content area
    content = tk.Frame(
        root,
        bg=BG_COLOR
    )

    content.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=5
    )

    # Robot face
    robot = RobotFace(content)

    robot.pack(
        side="left",
        fill="both",
        expand=True
    )

    # Conversation panel
    conversation = ConversationPanel(content)

    conversation.pack(
        side="right",
        fill="both",
        expand=True,
        padx=5
    )
    # Text input area
    input_frame = tk.Frame(root, bg=BG_COLOR)

    input_frame.pack(
        side="bottom",
        fill="x",
        padx=15,
        pady=5,
        before=content
    )

    message_entry = tk.Entry(
        input_frame,
        bg=PANEL_COLOR,
        fg="#FFFFFF",
        insertbackground=FACE_COLOR,
        font=("Arial", 12),
        relief="flat"
    )

    message_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=8,
        padx=(0, 10)
    )

    response_pending = False
    voice_finished = False
    if voice:
        voice_events = SimpleQueue()
        text_input = SimpleQueue()
        stop_event = Event()
        language_input = SimpleQueue()
        languages = {"Auto": "auto", "English": "en", "Tamil": "ta"}
        language_input.put(languages["Auto"])
        tk.Label(input_frame, text="Speech input", bg=BG_COLOR, fg=FACE_COLOR).pack(
            side="left", before=message_entry, padx=(0, 6)
        )
        language_control = ttk.Combobox(
            input_frame, values=tuple(languages), state="readonly", width=8
        )
        language_control.current(0)
        language_control.pack(side="left", before=message_entry, padx=(0, 10))
        language_control.bind(
            "<<ComboboxSelected>>",
            lambda event: language_input.put(languages[language_control.get()]),
        )

    def finish_reply():
        nonlocal response_pending

        robot.set_expression("standby")
        response_pending = False
        send_button.config(state="normal")

    def robot_reply():

        conversation.add_message(
            "robot",
            "Your message has been received."
        )

        robot.set_expression("speaking")

        root.after(2000, finish_reply)

    def send_message(event=None):
        nonlocal response_pending

        message = message_entry.get().strip()

        if not message or response_pending or voice_finished:
            return "break"

        if voice:
            message_entry.delete(0, tk.END)
            text_input.put(message)
            return "break"

        response_pending = True

        conversation.add_message(
            "user",
            message
        )

        message_entry.delete(0, tk.END)

        robot.set_expression("thinking")

        send_button.config(state="disabled")

        root.after(1000, robot_reply)

        return "break"

    send_button = tk.Button(
        input_frame,
        text="Send",
        bg=FACE_COLOR,
        fg=BG_COLOR,
        font=("Arial", 12, "bold"),
        relief="flat",
        command=send_message
    )

    send_button.pack(
        side="right",
        ipadx=15,
        ipady=4
    )

    message_entry.bind(
        "<Return>",
        send_message
    )

    def close():
        if voice:
            stop_event.set()
        root.destroy()

    def escape(event):
        if root.attributes("-fullscreen"):
            root.attributes("-fullscreen", False)
        else:
            close()

    root.protocol("WM_DELETE_WINDOW", close)
    root.bind("<Escape>", escape)
    root.bind(
        "<F11>",
        lambda event: root.attributes("-fullscreen", not root.attributes("-fullscreen")),
    )

    if voice:
        def run_voice():
            try:
                from taat_voice_assistant import main as start_voice

                start_voice(
                    on_event=lambda kind, value: voice_events.put((kind, value)),
                    text_input=text_input,
                    stop_event=stop_event,
                    language_input=language_input,
                )
            except Exception as error:
                print(f"Voice dashboard stopped: {error}")
                voice_events.put(("error", "Voice stopped. Check the terminal, then reopen the dashboard."))
            finally:
                voice_events.put(("finished", None))

        state = "standby"
        playing = False

        def process_voice_events():
            nonlocal state, playing, voice_finished

            while True:
                try:
                    kind, value = voice_events.get_nowait()
                except Empty:
                    break

                if kind == "state":
                    state = value
                elif kind == "playback":
                    playing = value
                elif kind in ("user", "robot"):
                    conversation.add_message(kind, value)
                elif kind == "error":
                    conversation.add_message("robot", value)
                elif kind == "finished":
                    voice_finished = True
                    state, playing = "standby", False
                    message_entry.config(state="disabled")
                    send_button.config(state="disabled")
                    language_control.config(state="disabled")

                expression = "speaking" if playing else state
                if expression != robot.current_state:
                    robot.set_expression(expression)

            if not voice_finished:
                root.after(20, process_voice_events)

        Thread(target=run_voice, daemon=True).start()
        root.after(0, process_voice_events)
    else:
        _add_demo_controls(root, robot, conversation, message_entry)

    try:
        root.mainloop()
    except KeyboardInterrupt:
        close()


def _add_demo_controls(root, robot, conversation, message_entry):
    controls = tk.Frame(
        root,
        bg=BG_COLOR
    )

    controls.pack(
        side="bottom",
        fill="x",
        pady=8
    )

    def change_state(state):
        robot.set_expression(state)

    for state in [
        "standby",
        "listening",
        "thinking",
        "speaking"
    ]:

        tk.Button(
            controls,
            text=state.capitalize(),
            bg=PANEL_COLOR,
            fg=FACE_COLOR,
            activebackground=FACE_COLOR,
            activeforeground=BG_COLOR,
            relief="flat",
            command=lambda s=state: change_state(s)
        ).pack(
            side="left",
            expand=True,
            padx=5
        )

    # Sample conversation
    conversation.add_message(
        "user",
        "Hello TAAT!"
    )

    conversation.add_message(
        "robot",
        "Hello! How can I help you today?"
    )

    # Keyboard testing
    for key, state in [
        ("1", "standby"),
        ("2", "listening"),
        ("3", "thinking"),
        ("4", "speaking")
    ]:
        root.bind(
            key,
            lambda event, s=state:
                change_state(s)
                if root.focus_get() != message_entry
                else None
        )
if __name__ == "__main__":
    main()
