class InlineKeyboardButton:
    def __init__(
        self,
        text,
        callback_data=None,
        url=None
    ):
        if not isinstance(text, str) or not text:
            raise ValueError("Button text is required")

        if bool(callback_data) == bool(url):
            raise ValueError(
                "Provide exactly one of callback_data or url"
            )

        if callback_data is not None:
            if not isinstance(callback_data, str):
                raise ValueError("Callback data must be a string")

            if not 1 <= len(callback_data.encode("utf-8")) <= 64:
                raise ValueError("Callback data must be 1-64 bytes")

        if url is not None:
            if not isinstance(url, str):
                raise ValueError("URL must be a string")

            if not url.startswith(("https://", "http://")):
                raise ValueError("Only HTTP and HTTPS URLs are supported")

        self.text = text
        self.callback_data = callback_data
        self.url = url

    def to_dict(self):
        result = {"text": self.text}

        if self.callback_data is not None:
            result["callback_data"] = self.callback_data

        if self.url is not None:
            result["url"] = self.url

        return result


class InlineKeyboard:
    def __init__(self):
        self.rows = []

    def add_row(self, *buttons):
        if not buttons:
            raise ValueError("Keyboard row cannot be empty")

        if not all(
            isinstance(button, InlineKeyboardButton)
            for button in buttons
        ):
            raise TypeError("Every item must be a keyboard button")

        self.rows.append(list(buttons))
        return self

    def to_dict(self):
        if not self.rows:
            raise ValueError("Keyboard must contain at least one row")

        return {
            "inline_keyboard": [
                [button.to_dict() for button in row]
                for row in self.rows
            ]
        }
