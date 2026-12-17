from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote

from .request import Request
from .response import Response
from .static import StaticFiles
from .config import WebConfig
from .router import Router


class VeltoServer:
    def __init__(
        self,
        host="127.0.0.1",
        port=8000,
        public_dir="public",
        max_request_size=1024 * 1024
    ):
        self.config = WebConfig(
            host,
            port,
            public_dir,
            max_request_size
        )

        self.host = self.config.host
        self.port = self.config.port
        self.public_dir = Path(self.config.public_dir).resolve()
        self.router = Router()
        self.static = StaticFiles(self.public_dir)

    def register(self, method, path, handler=None):
        def decorator(function):
            self.router.add(method, path, function)
            return function

        if handler is None:
            return decorator

        self.router.add(method, path, handler)
        return handler

    def get(self, path, handler=None):
        return self.register("GET", path, handler)

    def post(self, path, handler=None):
        return self.register("POST", path, handler)

    def put(self, path, handler=None):
        return self.register("PUT", path, handler)

    def delete(self, path, handler=None):
        return self.register("DELETE", path, handler)

    def start(self):
        server_instance = self

        class Handler(BaseHTTPRequestHandler):
            def send_result(self, result):
                if not isinstance(result, Response):
                    result = Response.html(str(result))

                result.send(self)

            def handle_route(self):
                request = Request(self)

                resolved = server_instance.router.resolve(
                    request.method,
                    request.path
                )

                if resolved is None:
                    allowed = server_instance.router.allowed_methods(
                        request.path
                    )

                    if allowed:
                        self.send_response(405)
                        self.send_header("Allow", ", ".join(allowed))
                        self.end_headers()
                    else:
                        Response.text("Not Found", 404).send(self)

                    return

                route, request.params = resolved

                if request.method in ("POST", "PUT", "DELETE"):
                    raw_length = self.headers.get("Content-Length")

                    if raw_length is None:
                        Response.text(
                            "Content-Length required", 411
                        ).send(self)
                        return

                    try:
                        length = int(raw_length)
                    except ValueError:
                        Response.text(
                            "Invalid request size", 400
                        ).send(self)
                        return

                    if length < 0:
                        Response.text(
                            "Invalid request size", 400
                        ).send(self)
                        return

                    if length > server_instance.config.max_request_size:
                        Response.text(
                            "Request too large", 413
                        ).send(self)
                        return

                    request.body = self.rfile.read(length)

                    if len(request.body) != length:
                        Response.text(
                            "Incomplete request body", 400
                        ).send(self)
                        return

                try:
                    self.send_result(route(request))
                except (ValueError, UnicodeDecodeError):
                    Response.text("Invalid request body", 400).send(self)
                except Exception:
                    Response.text(
                        "Internal Server Error", 500
                    ).send(self)

            def do_GET(self):
                request = Request(self)

                if server_instance.router.resolve(
                    "GET", request.path
                ):
                    self.handle_route()
                    return

                if server_instance.router.allowed_methods(request.path):
                    self.send_response(405)
                    self.send_header(
                        "Allow",
                        ", ".join(
                            server_instance.router.allowed_methods(
                                request.path
                            )
                        )
                    )
                    self.end_headers()
                    return

                relative = unquote(
                    request.path.lstrip("/")
                ) or "index.html"

                file_path = server_instance.static.get_file(relative)

                if file_path is None:
                    Response.text("Not Found", 404).send(self)
                    return

                try:
                    body = file_path.read_bytes()
                    content_type = server_instance.static.content_type(
                        file_path
                    )

                    Response(body, 200, content_type).send(self)
                except OSError:
                    Response.text(
                        "Internal Server Error", 500
                    ).send(self)

            def do_POST(self):
                self.handle_route()

            def do_PUT(self):
                self.handle_route()

            def do_DELETE(self):
                self.handle_route()

            def do_HEAD(self):
                request = Request(self)
                resolved = server_instance.router.resolve(
                    "GET", request.path
                )

                if resolved:
                    self.send_response(405)
                    self.send_header("Allow", "GET")
                    self.end_headers()
                    return

                relative = unquote(
                    request.path.lstrip("/")
                ) or "index.html"

                file_path = server_instance.static.get_file(relative)

                if file_path is None:
                    self.send_response(404)
                    self.end_headers()
                    return

                self.send_response(200)
                self.send_header(
                    "Content-Type",
                    server_instance.static.content_type(file_path)
                )
                self.send_header(
                    "Content-Length",
                    str(file_path.stat().st_size)
                )
                self.end_headers()

            def log_message(self, format, *args):
                print("Velto:", format % args)

        class VeltoHTTPServer(ThreadingHTTPServer):
            allow_reuse_address = True
            daemon_threads = True

        server = VeltoHTTPServer(
            (self.host, self.port),
            Handler
        )

        print(
            "Velto Web Server running at http://{}:{}".format(
                self.host,
                self.port
            )
        )

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nVelto Web Server stopped")
        finally:
            server.server_close()
