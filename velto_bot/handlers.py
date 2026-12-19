class CommandHandler:
    def __init__(self, command, callback, description=""):
        if not isinstance(command, str) or not command.strip():
            raise ValueError("Command is required")

        if not callable(callback):
            raise ValueError("Callback must be callable")

        self.command = command.strip().lstrip("/").lower()
        self.callback = callback
        self.description = description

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
        args = parts[1:]
        return self.callback(message, args)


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
            return bool(message.text) and not message.text.startswith("/")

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


class UnknownCommandHandler:
    def __init__(self, callback):
        if not callable(callback):
            raise ValueError("Callback must be callable")

        self.callback = callback

    def check(self, message):
        if message is None or not message.text:
            return False

        return message.text.strip().startswith("/")

    def handle(self, message):
        command = message.text.strip().split()[0]
        return self.callback(message, command)
