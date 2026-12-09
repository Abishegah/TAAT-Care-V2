
import tkinter as tk

# Window configuration
root = tk.Tk()
root.title("TAAT Care - Robot Face")
root.geometry("800x480")
root.configure(bg="#0B1423")

BG_COLOR = "#0B1423"
FACE_COLOR = "#56E5FA"

canvas = tk.Canvas(
    root,
    width=800,
    height=480,
    bg=BG_COLOR,
    highlightthickness=0
)
canvas.pack()

# Robot state
current_state = "standby"

# Eye animation variables
eye_offset = 0
target_offset = 0
eyes_closed = False

positions = [0, -40, 0, 40]
position_index = 0

# Mouth animation variables
mouth_frame = 0
mouth_sizes = [5, 15, 25, 12, 20, 8]

# Create eyes
left_eye = canvas.create_oval(
    220, 130, 320, 270,
    fill=FACE_COLOR,
    outline=""
)

right_eye = canvas.create_oval(
    480, 130, 580, 270,
    fill=FACE_COLOR,
    outline=""
)

# Status text
status_text = canvas.create_text(
    400, 420,
    text="TAAT CARE | STANDBY",
    fill=FACE_COLOR,
    font=("Arial", 16, "bold")
)


# Update eyes according to state
def update_eyes():

    if current_state == "listening":
        top, bottom = 110, 290
        offset = 0

    elif current_state == "thinking":
        top, bottom = 100, 240
        offset = 30

    else:
        top, bottom = 130, 270
        offset = eye_offset

    if eyes_closed:
        center = (top + bottom) / 2
        top = center - 5
        bottom = center + 5

    canvas.coords(
        left_eye,
        220 + offset, top,
        320 + offset, bottom
    )

    canvas.coords(
        right_eye,
        480 + offset, top,
        580 + offset, bottom
    )


# Change facial expression
def set_expression(state):
    global current_state
    global mouth_frame

    current_state = state
    mouth_frame = 0

    # Remove previous expression shapes
    canvas.delete("expression")

    if state == "standby":

        # Smiling mouth
        canvas.create_arc(
            340, 280, 460, 350,
            start=180,
            extent=180,
            style=tk.ARC,
            outline=FACE_COLOR,
            width=7,
            tags="expression"
        )

    elif state == "listening":

        # Small round mouth
        canvas.create_oval(
            380, 310, 420, 350,
            outline=FACE_COLOR,
            width=5,
            tags="expression"
        )

        # Left listening wave
        canvas.create_arc(
            150, 130, 210, 270,
            start=90,
            extent=180,
            style=tk.ARC,
            outline=FACE_COLOR,
            width=4,
            tags="expression"
        )

        # Right listening wave
        canvas.create_arc(
            590, 130, 650, 270,
            start=270,
            extent=180,
            style=tk.ARC,
            outline=FACE_COLOR,
            width=4,
            tags="expression"
        )

    elif state == "thinking":

        # Thinking dots
        for x in [360, 400, 440]:

            canvas.create_oval(
                x - 8, 325,
                x + 8, 341,
                fill=FACE_COLOR,
                outline="",
                tags="expression"
            )

    elif state == "speaking":

        # Animated speaking mouth
        canvas.create_oval(
            365, 325, 435, 335,
            outline=FACE_COLOR,
            width=5,
            tags=("expression", "speaking_mouth")
        )

    # Update status
    canvas.itemconfig(
        status_text,
        text=f"TAAT CARE | {state.upper()}"
    )

    update_eyes()


# Open eyes
def open_eyes():
    global eyes_closed

    eyes_closed = False
    update_eyes()

    root.after(3000, blink)


# Blink eyes
def blink():
    global eyes_closed

    eyes_closed = True
    update_eyes()

    root.after(150, open_eyes)


# Smooth eye movement
def animate_eyes():
    global eye_offset

    if eye_offset < target_offset:
        eye_offset = min(
            eye_offset + 2,
            target_offset
        )

    elif eye_offset > target_offset:
        eye_offset = max(
            eye_offset - 2,
            target_offset
        )

    update_eyes()

    root.after(20, animate_eyes)


# Change eye direction
def change_direction():
    global target_offset
    global position_index

    target_offset = positions[position_index]

    position_index = (
        position_index + 1
    ) % len(positions)

    root.after(2000, change_direction)


# Speaking mouth animation
def animate_mouth():
    global mouth_frame

    if current_state == "speaking":

        size = mouth_sizes[mouth_frame]

        canvas.coords(
            "speaking_mouth",
            365, 330 - size,
            435, 330 + size
        )

        mouth_frame = (
            mouth_frame + 1
        ) % len(mouth_sizes)

    root.after(120, animate_mouth)


# Keyboard controls for testing
root.bind(
    "1",
    lambda event: set_expression("standby")
)

root.bind(
    "2",
    lambda event: set_expression("listening")
)

root.bind(
    "3",
    lambda event: set_expression("thinking")
)

root.bind(
    "4",
    lambda event: set_expression("speaking")
)

root.bind(
    "<Escape>",
    lambda event: root.destroy()
)

# Initial expression
set_expression("standby")

# Start animations
root.after(3000, blink)
root.after(20, animate_eyes)
root.after(1000, change_direction)
root.after(120, animate_mouth)

# Run application
root.mainloop()
