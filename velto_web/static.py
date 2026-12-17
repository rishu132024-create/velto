from pathlib import Path

CONTENT_TYPES = {
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".json": "application/json",
    ".txt": "text/plain; charset=utf-8"
}

class StaticFiles:
    def __init__(self, directory="static"):
        self.directory = Path(directory).resolve()

    def get_file(self, filename):
        path = (self.directory / filename).resolve()

        if not path.is_relative_to(self.directory):
            return None

        if not path.is_file():
            return None

        return path

    def content_type(self, path):
        return CONTENT_TYPES.get(
            path.suffix.lower(),
            "application/octet-stream"
        )

    def read(self, filename):
        path = self.get_file(filename)

        if path is None:
            return None

        return path.read_bytes()
