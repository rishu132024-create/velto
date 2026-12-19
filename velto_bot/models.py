from dataclasses import dataclass, field


@dataclass
class Message:
    chat_id: int
    text: str = ""
    user_id: int = 0
    username: str = ""

    @classmethod
    def from_dict(cls, data):
        chat = data.get("chat", {})
        user = data.get("from", {})

        return cls(
            chat_id=chat.get("id", 0),
            text=data.get("text", ""),
            user_id=user.get("id", 0),
            username=user.get("username", "")
        )


@dataclass
class Update:
    update_id: int
    message: Message = None
    raw_data: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data):
        message_data = data.get("message")
        if message_data is None:
            message_data = data.get("edited_message")

        message = None

        if message_data:
            message = Message.from_dict(message_data)

        return cls(
            update_id=data.get("update_id", 0),
            message=message,
            raw_data=data
        )
