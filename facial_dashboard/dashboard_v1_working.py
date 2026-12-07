
import tkinter as tk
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


# Main dashboard
def main():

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

    # Testing controls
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
    root.bind(
        "1",
        lambda event: change_state("standby")
    )

    root.bind(
        "2",
        lambda event: change_state("listening")
    )

    root.bind(
        "3",
        lambda event: change_state("thinking")
    )

    root.bind(
        "4",
        lambda event: change_state("speaking")
    )

    root.bind(
        "<Escape>",
        lambda event: root.destroy()
    )

    root.mainloop()


if __name__ == "__main__":
    main()
