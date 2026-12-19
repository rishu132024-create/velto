import json
import urllib.request
import urllib.error


class TelegramAPIError(Exception):
    def __init__(self, message, error_code=None):
        super().__init__(message)
        self.error_code = error_code


class TelegramClient:
    BASE_URL = "https://api.telegram.org"

    def __init__(self, token, timeout=15):
        if not isinstance(token, str) or not token.strip():
            raise ValueError("Telegram bot token is required")

        if not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError("Timeout must be greater than zero")

        self.token = token.strip()
        self.timeout = timeout

    def request(self, method, params=None):
        if not isinstance(method, str) or not method:
            raise ValueError("API method is required")

        if not method.replace("_", "").isalnum():
            raise ValueError("Invalid API method")

        url = f"{self.BASE_URL}/bot{self.token}/{method}"
        payload = json.dumps(params or {}).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "VeltoBot/1.0"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout
            ) as response:
                raw_data = response.read()

        except urllib.error.HTTPError as error:
            raw_data = error.read()

            try:
                result = json.loads(raw_data.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                raise TelegramAPIError(
                    "Telegram HTTP request failed",
                    error.code
                ) from None

            raise TelegramAPIError(
                result.get("description", "Telegram API request failed"),
                result.get("error_code", error.code)
            ) from None

        except urllib.error.URLError:
            raise ConnectionError(
                "Could not connect to Telegram API"
            ) from None

        try:
            result = json.loads(raw_data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise TelegramAPIError(
                "Telegram returned invalid JSON"
            ) from None

        if not isinstance(result, dict):
            raise TelegramAPIError("Invalid Telegram API response")

        if not result.get("ok", False):
            raise TelegramAPIError(
                result.get("description", "Telegram API request failed"),
                result.get("error_code")
            )

        return result.get("result")

    def get_me(self):
        return self.request("getMe")

    def send_message(self, chat_id, text, **options):
        if not isinstance(chat_id, (int, str)) or isinstance(chat_id, bool):
            raise ValueError("Invalid chat ID")

        if not isinstance(text, str) or not text:
            raise ValueError("Message text is required")

        params = {
            "chat_id": chat_id,
            "text": text
        }

        allowed_options = {
            "parse_mode",
            "disable_notification",
            "protect_content",
            "reply_to_message_id"
        }

        for key, value in options.items():
            if key not in allowed_options:
                raise ValueError(f"Unsupported option: {key}")

            params[key] = value

        return self.request("sendMessage", params)

    def get_updates(
        self,
        offset=None,
        timeout=0,
        allowed_updates=None
    ):
        if not isinstance(timeout, int) or timeout < 0:
            raise ValueError("Update timeout must be a non-negative integer")

        params = {"timeout": timeout}

        if offset is not None:
            if not isinstance(offset, int):
                raise ValueError("Offset must be an integer")
            params["offset"] = offset

        if allowed_updates is not None:
            params["allowed_updates"] = allowed_updates

        return self.request("getUpdates", params)
