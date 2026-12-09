
import tkinter as tk
from queue import Empty, SimpleQueue
from threading import Event, Thread
from tkinter import ttk

if __package__:
    from .conversation_panel import ConversationPanel, tamil_font_family
else:
    from conversation_panel import ConversationPanel, tamil_font_family

BG_COLOR = "#0B1423"
FACE_COLOR = "#56E5FA"
PANEL_COLOR = "#152438"
FACE_WIDTH, FACE_HEIGHT = 400, 360


def compact_layout(width, height):
    return width < 640 or height < 420


class RobotFace(tk.Canvas):

    def __init__(self, parent):

        super().__init__(
            parent,
            width=FACE_WIDTH,
            height=FACE_HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0
        )

        self.current_state = "standby"
        self.face_scale = 1.0
        self.face_offset = (0, 0)

        self.eye_offset = 0
        self.target_offset = 0
        self.eyes_closed = False

        self.positions = [0, -20, 0, 20]
        self.position_index = 0
        self.compact = False
        self.eye_job = None

        self.mouth_frame = 0
        self.mouth_sizes = [3, 10, 18, 8, 14, 5]
        self.mouth_job = None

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
        self.bind("<Configure>", self.resize_face)

        # Start animations
        self.after(3000, self.blink)
        self.after(1000, self.change_direction)

    def face_coords(self, *coords):
        return tuple(
            value * self.face_scale + self.face_offset[index % 2]
            for index, value in enumerate(coords)
        )

    def resize_face(self, event):
        self.face_scale = min(event.width / FACE_WIDTH, event.height / FACE_HEIGHT)
        self.face_offset = (
            (event.width - FACE_WIDTH * self.face_scale) / 2,
            (event.height - FACE_HEIGHT * self.face_scale) / 2,
        )
        self.coords(self.status_text, *self.face_coords(200, 320))
        self.itemconfig(
            self.status_text, font=("Arial", max(8, round(16 * self.face_scale)), "bold")
        )
        self.draw_expression()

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
            *self.face_coords(85 + offset, top, 155 + offset, bottom)
        )

        self.coords(
            self.right_eye,
            *self.face_coords(245 + offset, top, 315 + offset, bottom)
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
        if self.eye_job is not None and state in ("listening", "thinking"):
            self.after_cancel(self.eye_job)
            self.eye_job = None
        if self.mouth_job is not None:
            self.after_cancel(self.mouth_job)
            self.mouth_job = None
        self.draw_expression()
        self.schedule_eye_motion()
        if state == "speaking":
            self.mouth_job = self.after(160 if self.compact else 120, self.animate_mouth)

    def draw_expression(self):
        state = self.current_state

        self.delete("expression")

        if state == "standby":

            self.create_arc(
                *self.face_coords(155, 205, 245, 260),
                start=180,
                extent=180,
                style=tk.ARC,
                outline=FACE_COLOR,
                width=max(1, 5 * self.face_scale),
                tags="expression"
            )

        elif state == "listening":

            self.create_oval(
                *self.face_coords(185, 220, 215, 250),
                outline=FACE_COLOR,
                width=max(1, 4 * self.face_scale),
                tags="expression"
            )

            self.create_arc(
                *self.face_coords(35, 80, 75, 180),
                start=90,
                extent=180,
                style=tk.ARC,
                outline=FACE_COLOR,
                width=max(1, 3 * self.face_scale),
                tags="expression"
            )

            self.create_arc(
                *self.face_coords(325, 80, 365, 180),
                start=270,
                extent=180,
                style=tk.ARC,
                outline=FACE_COLOR,
                width=max(1, 3 * self.face_scale),
                tags="expression"
            )

        elif state == "thinking":

            for x in [175, 200, 225]:

                self.create_oval(
                    *self.face_coords(x - 5, 230, x + 5, 240),
                    fill=FACE_COLOR,
                    outline="",
                    tags="expression"
                )

        elif state == "speaking":

            self.create_oval(
                *self.face_coords(175, 232, 225, 238),
                outline=FACE_COLOR,
                width=max(1, 4 * self.face_scale),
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

    def schedule_eye_motion(self):
        if (
            self.eye_job is None
            and self.current_state in ("standby", "speaking")
            and self.eye_offset != self.target_offset
        ):
            self.eye_job = self.after(60 if self.compact else 20, self.animate_eyes)

    def animate_eyes(self):
        self.eye_job = None
        if self.current_state not in ("standby", "speaking"):
            return

        delta = self.target_offset - self.eye_offset
        if delta:
            step = 3 if self.compact else 1
            self.eye_offset += max(-step, min(step, delta))
            self.update_eyes()
            self.schedule_eye_motion()

    def change_direction(self):

        self.target_offset = self.positions[
            self.position_index
        ]

        self.position_index = (
            self.position_index + 1
        ) % len(self.positions)

        self.schedule_eye_motion()
        self.after(2000, self.change_direction)

    # Speaking animation
    def animate_mouth(self):
        self.mouth_job = None
        if self.current_state != "speaking":
            return

        size = self.mouth_sizes[self.mouth_frame]
        self.coords(
            "speaking_mouth", *self.face_coords(175, 235 - size, 225, 235 + size)
        )
        self.mouth_frame = (self.mouth_frame + 1) % len(self.mouth_sizes)
        self.mouth_job = self.after(160 if self.compact else 120, self.animate_mouth)


def main(*, voice=False, size=None, fullscreen=False, face_only=False,
         camera_index=None, camera_backend="opencv", vision_trace=None):

    root = tk.Tk()
    root.title("TAAT Care - Interactive Dashboard")
    screen = (root.winfo_screenwidth(), root.winfo_screenheight())
    small_display = size is None and compact_layout(*screen)
    # Leave room for window decorations when leaving fullscreen on a small screen.
    window_width = min(800, max(1, screen[0] - (16 if small_display else 0)))
    window_height = min(480, max(1, screen[1] - (56 if small_display else 0)))
    width, height = size or (window_width, window_height)
    root.geometry(f"{width}x{height}")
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

    robot.grid(row=0, column=0, sticky="nsew")

    # Conversation panel
    conversation = ConversationPanel(content)

    conversation.grid(row=0, column=1, sticky="nsew")
    # Text input area
    input_frame = tk.Frame(root, bg=BG_COLOR)

    input_frame.pack(
        side="bottom",
        fill="x",
        padx=15,
        pady=5,
        before=content
    )

    text_family = tamil_font_family(root)
    message_entry = tk.Entry(
        input_frame,
        bg=PANEL_COLOR,
        fg="#FFFFFF",
        insertbackground=FACE_COLOR,
        font=(text_family, 12),
        width=1,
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
    workers = []
    if voice:
        voice_events = SimpleQueue()
        text_input = SimpleQueue()
        stop_event = Event()
        language_input = SimpleQueue()
        languages = {"Auto": "auto", "English": "en", "Tamil": "ta"}
        language_input.put(languages["Auto"])
        language_label = tk.Label(input_frame, text="Speech input", bg=BG_COLOR, fg=FACE_COLOR)
        language_label.pack(side="left", before=message_entry, padx=(0, 6))
        language_control = ttk.Combobox(
            input_frame, values=tuple(languages), state="readonly", width=8,
            font=("Arial", 12),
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

    toolbar = tk.Frame(root, bg=BG_COLOR)
    toolbar.pack(side="bottom", fill="x", before=input_frame, padx=10, pady=(0, 4))
    vision_presence = None
    if voice and camera_index is not None:
        from vision.dashboard_camera import DashboardPresence, watch_camera

        vision_presence = DashboardPresence(vision_trace)
        camera_status = tk.Label(root, text="Starting camera…", bg=BG_COLOR, fg=FACE_COLOR)
        camera_status.pack(side="bottom", before=input_frame)

    def toggle_face_only():
        nonlocal face_only
        face_only = not face_only
        apply_layout(root.winfo_width(), root.winfo_height())

    def set_fullscreen(enabled):
        root.attributes("-fullscreen", enabled)
        fullscreen_button.configure(text="Windowed" if enabled else "Full screen")

    def escape(event):
        if root.attributes("-fullscreen"):
            set_fullscreen(False)
        else:
            close()

    face_button = tk.Button(toolbar, text="Face only", command=toggle_face_only)
    fullscreen_button = tk.Button(
        toolbar, text="Full screen",
        command=lambda: set_fullscreen(not root.attributes("-fullscreen")),
    )
    exit_button = tk.Button(toolbar, text="Exit", command=close)
    toolbar_buttons = (face_button, fullscreen_button, exit_button)
    for button in toolbar_buttons:
        button.configure(bg=PANEL_COLOR, fg=FACE_COLOR, relief="flat", font=("Arial", 11))
        button.pack(side="left", fill="x", expand=True, padx=2)

    last_layout = None

    def apply_layout(client_width, client_height):
        nonlocal last_layout
        compact = compact_layout(client_width, client_height)
        stacked = client_width < client_height
        layout = compact, stacked, face_only
        if layout == last_layout:
            return
        last_layout = layout

        if compact:
            heading.pack_forget()
            subtitle.pack_forget()
        else:
            heading.pack(pady=(8, 0), before=toolbar)
            subtitle.pack(before=toolbar)

        content.pack_configure(padx=4 if compact else 10, pady=2 if compact else 5)
        robot.compact = compact
        conversation.set_compact(compact)
        side_by_side = not (face_only or stacked)
        column_group = "split" if side_by_side else ""
        content.grid_columnconfigure(0, weight=2 if compact else 1, uniform=column_group)
        content.grid_columnconfigure(
            1, weight=(3 if compact else 1) if side_by_side else 0, uniform=column_group,
        )
        row_group = "split" if stacked and not face_only else ""
        content.grid_rowconfigure(0, weight=1, uniform=row_group)
        content.grid_rowconfigure(1, weight=1 if row_group else 0, uniform=row_group)
        face_button.configure(text="Show conversation" if face_only else "Face only")

        if face_only:
            input_frame.pack_forget()
            conversation.grid_remove()
        else:
            input_frame.pack(
                side="bottom", fill="x", before=content,
                padx=6 if compact else 15, pady=3 if compact else 5,
            )
            conversation.grid(
                row=1 if stacked else 0, column=0 if stacked else 1,
                sticky="nsew", padx=2 if compact else 5,
            )

        for button in toolbar_buttons:
            button.pack_configure(ipady=12 if compact else 4)
        send_button.pack_configure(ipady=11 if compact else 4)
        message_entry.pack_configure(ipady=11 if compact else 8)
        if voice:
            language_label.configure(text="Speech" if compact else "Speech input")
            language_control.pack_configure(ipady=8 if compact else 0)

    def resize_dashboard(event):
        if event.widget is root:
            apply_layout(event.width, event.height)

    root.bind("<Configure>", resize_dashboard)
    apply_layout(width, height)
    if fullscreen or small_display:
        set_fullscreen(True)

    root.protocol("WM_DELETE_WINDOW", close)
    root.bind("<Escape>", escape)
    root.bind(
        "<F11>",
        lambda event: set_fullscreen(not root.attributes("-fullscreen")),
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
                    greeting=vision_presence.greeting if vision_presence is not None else None,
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
                elif kind == "camera" and vision_presence is not None:
                    camera_status.configure(text=value)
                elif kind == "finished":
                    voice_finished = True
                    state, playing = "standby", False
                    message_entry.config(state="disabled")
                    send_button.config(state="disabled")
                    language_control.config(state="disabled")

                expression = "speaking" if playing else state
                if expression != robot.current_state:
                    robot.set_expression(expression)

            if not voice_finished or vision_presence is not None:
                root.after(20, process_voice_events)

        if vision_presence is not None:
            workers.append(Thread(
                target=watch_camera,
                args=(camera_index, vision_presence,
                      lambda status: voice_events.put(("camera", status)), stop_event),
                kwargs={"backend": camera_backend},
                name="TAAT camera",
                daemon=False,
            ))
        workers.append(Thread(target=run_voice, name="TAAT voice", daemon=False))
        root.after(0, process_voice_events)
    else:
        _add_demo_controls(root, robot, conversation, message_entry)

    try:
        for worker in workers:
            worker.start()
        root.mainloop()
    except KeyboardInterrupt:
        close()
    finally:
        if voice:
            stop_event.set()
            # Let the workers finish cancellation and release their devices before Python exits.
            for worker in workers:
                if worker.ident is not None:
                    worker.join()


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
