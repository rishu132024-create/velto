class WebConfig:
    def __init__(
        self,
        host="127.0.0.1",
        port=8000,
        public_dir="public",
        max_request_size=1024 * 1024
    ):
        if not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError("Invalid server port")

        if not isinstance(max_request_size, int) or max_request_size < 1:
            raise ValueError("Invalid request size limit")

        self.host = host
        self.port = port
        self.public_dir = public_dir
        self.max_request_size = max_request_size
