
import tkinter as tk
from tkinter import font as tkfont

# Dashboard colours
BG_COLOR = "#0B1423"
PANEL_COLOR = "#152438"
FACE_COLOR = "#56E5FA"
TEXT_COLOR = "#FFFFFF"


def tamil_font_family(parent):
    available = {family.casefold(): family for family in tkfont.families(parent)}
    for family in ("Noto Sans Tamil", "Nirmala UI", "Latha", "Lohit Tamil"):
        if family.casefold() in available:
            return available[family.casefold()]
    return tkfont.nametofont("TkDefaultFont", root=parent).actual("family")


class ConversationPanel(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg=PANEL_COLOR
        )
        family = tamil_font_family(self)
        self.message_font = tkfont.Font(root=self, family=family, size=12)
        self.speaker_font = tkfont.Font(root=self, family=family, size=12, weight="bold")

        # Panel heading
        self.heading = tk.Label(
            self,
            text="LIVE CONVERSATION",
            bg=PANEL_COLOR,
            fg=FACE_COLOR,
            font=("Arial", 14, "bold")
        )

        self.heading.pack(
            pady=(10, 5)
        )

        # Conversation container
        self.container = tk.Frame(
            self,
            bg=PANEL_COLOR
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        # Scrollbar
        self.scrollbar = tk.Scrollbar(
            self.container
        )

        self.scrollbar.pack(
            side="right",
            fill="y"
        )

        # Conversation text area
        self.chat_box = tk.Text(
            self.container,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=self.message_font,
            wrap="word",
            height=8,
            width=1,
            relief="flat",
            padx=12,
            pady=10,
            yscrollcommand=self.scrollbar.set
        )

        self.chat_box.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.scrollbar.config(
            command=self.chat_box.yview
        )

        # Message colours
        self.chat_box.tag_config(
            "user",
            foreground=FACE_COLOR,
            font=self.speaker_font
        )

        self.chat_box.tag_config(
            "robot",
            foreground="#86EFAC",
            font=self.speaker_font
        )

        self.chat_box.config(
            state="disabled"
        )
        self.compact = False
        self.drag_y = None
        self.chat_box.bind("<ButtonPress-1>", self.start_drag)
        self.chat_box.bind("<B1-Motion>", self.scroll_drag)
        self.chat_box.bind("<ButtonRelease-1>", self.stop_drag)

    def set_compact(self, compact):
        self.compact = compact
        size = 11 if compact else 12
        self.message_font.configure(size=size)
        self.speaker_font.configure(size=size)
        self.heading.configure(
            text="LIVE SUBTITLES" if compact else "LIVE CONVERSATION",
            font=("Arial", 10 if compact else 14, "bold"),
        )
        self.heading.pack_configure(pady=(4, 2) if compact else (10, 5))
        self.container.pack_configure(padx=4 if compact else 15, pady=4 if compact else 10)
        self.scrollbar.configure(width=36 if compact else 16)
        self.chat_box.configure(
            height=1 if compact else 8,
            padx=6 if compact else 12,
            pady=5 if compact else 10,
        )

    def start_drag(self, event):
        if self.compact:
            self.drag_y = event.y
            return "break"

    def scroll_drag(self, event):
        if self.compact and self.drag_y is not None:
            line_height = self.message_font.metrics("linespace")
            lines = int((event.y - self.drag_y) / line_height)
            if lines:
                self.chat_box.yview_scroll(-lines, "units")
                self.drag_y += lines * line_height
            return "break"

    def stop_drag(self, event):
        if self.compact:
            self.drag_y = None
            return "break"

    # Display conversation message
    def add_message(self, speaker, message):

        self.chat_box.config(
            state="normal"
        )

        if speaker.lower() == "user":

            self.chat_box.insert(
                "end",
                "USER\n",
                "user"
            )

        else:

            self.chat_box.insert(
                "end",
                "TAAT CARE\n",
                "robot"
            )

        self.chat_box.insert(
            "end",
            message + "\n\n"
        )

        # Automatically scroll down
        self.chat_box.see("end")

        self.chat_box.config(
            state="disabled"
        )


# Standalone testing
if __name__ == "__main__":

    root = tk.Tk()

    root.title(
        "TAAT Care - Conversation Test"
    )

    root.geometry("800x400")
    root.configure(bg=BG_COLOR)

    panel = ConversationPanel(root)

    panel.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    # Sample conversation
    panel.add_message(
        "user",
        "Hello TAAT, how are you?"
    )

    panel.add_message(
        "robot",
        "I am doing well. How can I help you today?"
    )

    # Simulate incoming messages
    root.after(
        3000,
        lambda: panel.add_message(
            "user",
            "Can you help me with my studies?"
        )
    )

    root.after(
        6000,
        lambda: panel.add_message(
            "robot",
            "Of course! What would you like to learn?"
        )
    )

    root.bind(
        "<Escape>",
        lambda event: root.destroy()
    )

    root.mainloop()
