from collections import deque
class ShortTermMemory:
    def __init__(self, max_turns=20):
        self.d = deque(maxlen=max_turns)
    def add(self, role, content): self.d.append({"role": role, "content": content})
    def messages(self): return list(self.d)
    def clear(self): self.d.clear()
