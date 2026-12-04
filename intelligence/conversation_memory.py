from collections import deque


class ConversationMemory:

    def __init__(self, max_exchanges=10):
        self.history = deque(maxlen=max_exchanges * 2)

    def add_exchange(self, user_message, assistant_message):
        self.history.append({
            "role": "user",
            "content": user_message
        })

        self.history.append({
            "role": "assistant",
            "content": assistant_message
        })

    def get_messages(self):
        return list(self.history)

    def clear(self):
        self.history.clear()

    def count(self):
        return len(self.history) // 2
