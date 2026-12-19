class CallbackQuery:
    def __init__(
        self,
        callback_id,
        data="",
        user_id=0,
        message=None,
        raw_data=None
    ):
        self.id = callback_id
        self.data = data
        self.user_id = user_id
        self.message = message
        self.raw_data = raw_data or {}

    @classmethod
    def from_dict(cls, data):
        user = data.get("from") or {}
        message_data = data.get("message")

        message = None

        if message_data:
            from velto_bot.models import Message
            message = Message.from_dict(message_data)

        return cls(
            callback_id=data.get("id", ""),
            data=data.get("data", ""),
            user_id=user.get("id", 0),
            message=message,
            raw_data=data
        )


class CallbackHandler:
    def __init__(self, callback, pattern=None):
        if not callable(callback):
            raise ValueError("Callback must be callable")

        self.callback = callback
        self.pattern = pattern

    def check(self, query):
        if query is None:
            return False

        if self.pattern is None:
            return True

        return query.data == self.pattern

    def handle(self, query):
        return self.callback(query)


class CallbackRouter:
    def __init__(self):
        self.handlers = []

    def add_handler(self, handler):
        if not isinstance(handler, CallbackHandler):
            raise TypeError("Expected CallbackHandler")

        self.handlers.append(handler)
        return handler

    def dispatch(self, query):
        if isinstance(query, dict):
            query = CallbackQuery.from_dict(query)

        if not isinstance(query, CallbackQuery):
            raise TypeError("Expected CallbackQuery or dictionary")

        for handler in self.handlers:
            if handler.check(query):
                return handler.handle(query)

        return None
