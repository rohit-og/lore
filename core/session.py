from dataclasses import dataclass, field
from characters.definitions import Character


@dataclass
class Session:
    character: Character
    history: list[dict] = field(default_factory=list)

    def add_user_message(self, content: str) -> None:
        self.history.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str) -> None:
        self.history.append({"role": "assistant", "content": content})

    def get_messages(self) -> list[dict]:
        return self.history.copy()

    def clear(self) -> None:
        self.history.clear()

    @property
    def message_count(self) -> int:
        return len(self.history)