
import tkinter as tk

# Dashboard colours
BG_COLOR = "#0B1423"
PANEL_COLOR = "#152438"
FACE_COLOR = "#56E5FA"
TEXT_COLOR = "#FFFFFF"


class ConversationPanel(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg=PANEL_COLOR
        )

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
            font=("Arial", 12),
            wrap="word",
            height=8,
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
            font=("Arial", 12, "bold")
        )

        self.chat_box.tag_config(
            "robot",
            foreground="#86EFAC",
            font=("Arial", 12, "bold")
        )

        self.chat_box.config(
            state="disabled"
        )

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
