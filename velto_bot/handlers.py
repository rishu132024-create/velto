class CommandHandler:
    def __init__(self, command, callback):
        if not isinstance(command, str) or not command:
            raise ValueError("Command is required")

        if not callable(callback):
            raise ValueError("Callback must be callable")

        self.command = command.lstrip("/").lower()
        self.callback = callback

    def check(self, message):
        if not message or not message.text:
            return False

        parts = message.text.strip().split()

        if not parts or not parts[0].startswith("/"):
            return False

        command = parts[0][1:].split("@")[0].lower()

        return command == self.command

    def handle(self, message):
        parts = message.text.strip().split()
        return self.callback(message, parts[1:])


class MessageHandler:
    def __init__(self, callback, text_only=True):
        if not callable(callback):
            raise ValueError("Callback must be callable")

        self.callback = callback
        self.text_only = text_only

    def check(self, message):
        if message is None:
            return False

        if self.text_only:
            return bool(message.text)

        return True

    def handle(self, message):
        return self.callback(message)


class ContentHandler:
    SUPPORTED_TYPES = {
        "text",
        "photo",
        "document",
        "sticker",
        "location",
        "contact",
        "unknown"
    }

    def __init__(self, message_type, callback):
        if message_type not in self.SUPPORTED_TYPES:
            raise ValueError("Unsupported message type")

        if not callable(callback):
            raise ValueError("Callback must be callable")

        self.message_type = message_type
        self.callback = callback

    def check(self, message):
        return (
            message is not None
            and message.message_type == self.message_type
        )

    def handle(self, message):
        return self.callback(message)
