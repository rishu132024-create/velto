from dataclasses import dataclass, field


@dataclass
class Message:
    chat_id: int
    text: str = ""
    user_id: int = 0
    username: str = ""
    message_id: int = 0
    photo: list = field(default_factory=list)
    document: dict = None
    sticker: dict = None
    location: dict = None
    contact: dict = None
    raw_data: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data):
        chat = data.get("chat") or {}
        user = data.get("from") or {}

        return cls(
            chat_id=chat.get("id", 0),
            text=data.get("text", ""),
            user_id=user.get("id", 0),
            username=user.get("username", ""),
            message_id=data.get("message_id", 0),
            photo=data.get("photo", []),
            document=data.get("document"),
            sticker=data.get("sticker"),
            location=data.get("location"),
            contact=data.get("contact"),
            raw_data=data
        )

    @property
    def message_type(self):
        if self.text:
            return "text"
        if self.photo:
            return "photo"
        if self.document:
            return "document"
        if self.sticker:
            return "sticker"
        if self.location:
            return "location"
        if self.contact:
            return "contact"
        return "unknown"


@dataclass
class Update:
    update_id: int
    message: Message = None
    raw_data: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data):
        message_data = (
            data.get("message")
            or data.get("edited_message")
        )

        message = None

        if message_data:
            message = Message.from_dict(message_data)

        return cls(
            update_id=data.get("update_id", 0),
            message=message,
            raw_data=data
        )
