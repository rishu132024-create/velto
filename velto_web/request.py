import json
from urllib.parse import urlparse, parse_qs, unquote


class Request:
    def __init__(self, handler):
        parsed = urlparse(handler.path)

        self.method = handler.command
        self.path = unquote(parsed.path)
        self.query = parse_qs(parsed.query)
        self.headers = handler.headers
        self.body = b""
        self.params = {}

    def get_query(self, key, default=None):
        values = self.query.get(key)

        if not values:
            return default

        return values[0]

    def json(self):
        if not self.body:
            return {}

        try:
            return json.loads(self.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Invalid JSON data")

    def text(self):
        return self.body.decode("utf-8")

    def form(self):
        content_type = self.headers.get("Content-Type", "")

        if "application/x-www-form-urlencoded" not in content_type:
            raise ValueError("Unsupported form content type")

        values = parse_qs(
            self.text(),
            keep_blank_values=True
        )

        return {
            key: items[0] if len(items) == 1 else items
            for key, items in values.items()
        }

    def get_form(self, key, default=None):
        return self.form().get(key, default)
