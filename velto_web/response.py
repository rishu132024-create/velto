import json

class Response:
    def __init__(
        self,
        body="",
        status=200,
        content_type="text/html; charset=utf-8",
        headers=None
    ):
        self.body = body
        self.status = status
        self.content_type = content_type
        self.headers = headers or {}

    def send(self, handler):
        if isinstance(self.body, str):
            body = self.body.encode("utf-8")
        else:
            body = self.body

        handler.send_response(self.status)
        handler.send_header("Content-Type", self.content_type)

        for key, value in self.headers.items():
            handler.send_header(key, value)

        handler.send_header("Content-Length", str(len(body)))
        handler.end_headers()

        if handler.command != "HEAD":
            handler.wfile.write(body)

    @classmethod
    def html(cls, content, status=200):
        return cls(content, status, "text/html; charset=utf-8")

    @classmethod
    def text(cls, content, status=200):
        return cls(content, status, "text/plain; charset=utf-8")

    @classmethod
    def json(cls, data, status=200):
        content = json.dumps(data, ensure_ascii=False)
        return cls(content, status, "application/json; charset=utf-8")

    @classmethod
    def redirect(cls, location, status=302):
        return cls(
            "",
            status,
            "text/plain; charset=utf-8",
            {"Location": location}
        )
