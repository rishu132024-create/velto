from velto_bot.models import Update


class Bot:
    def __init__(self, token=None, name="VeltoBot"):
        self.token = token
        self.name = name
        self.handlers = []

    def add_handler(self, handler):
        if not callable(getattr(handler, "check", None)):
            raise TypeError("Invalid handler: check() is required")

        if not callable(getattr(handler, "handle", None)):
            raise TypeError("Invalid handler: handle() is required")

        self.handlers.append(handler)
        return handler

    def process_update(self, update):
        if isinstance(update, dict):
            update = Update.from_dict(update)

        if not isinstance(update, Update):
            raise TypeError("Expected Update or dictionary")

        message = update.message

        if message is None:
            return None

        for handler in self.handlers:
            if handler.check(message):
                return handler.handle(message)

        return None

    def process_updates(self, updates):
        results = []

        for update in updates:
            results.append(self.process_update(update))

        return results

    def handler_count(self):
        return len(self.handlers)
