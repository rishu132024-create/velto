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
            return bool(message.text)

        return True

    def handle(self, message):
        return self.callback(message)

