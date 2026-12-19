import os
import json
import mimetypes
import secrets
import urllib.request
import urllib.error
from pathlib import Path

from velto_bot.telegram import TelegramAPIError


class TelegramFileManager:
    def __init__(self, client, max_size=20 * 1024 * 1024):
        if not isinstance(max_size, int) or max_size <= 0:
            raise ValueError("Maximum file size must be positive")

        self.client = client
        self.max_size = max_size

    def upload(self, chat_id, file_path, file_type="document", caption=None):
        if file_type not in ("document", "photo"):
            raise ValueError("File type must be document or photo")

        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError("File not found")

        size = path.stat().st_size

        if size == 0:
            raise ValueError("Empty files cannot be uploaded")

        if size > self.max_size:
            raise ValueError("File exceeds maximum allowed size")

        method = (
            "sendDocument"
            if file_type == "document"
            else "sendPhoto"
        )

        field_name = file_type
        boundary = secrets.token_hex(16)

        content_type = (
            mimetypes.guess_type(path.name)[0]
            or "application/octet-stream"
        )

        fields = {"chat_id": str(chat_id)}

        if caption is not None:
            if not isinstance(caption, str):
                raise ValueError("Caption must be a string")
            fields["caption"] = caption

        body = bytearray()

        for key, value in fields.items():
            body.extend(f"--{boundary}\r\n".encode())
            body.extend(
                f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode()
            )
            body.extend(value.encode("utf-8"))
            body.extend(b"\r\n")

        body.extend(f"--{boundary}\r\n".encode())
        body.extend(
            (
                f'Content-Disposition: form-data; name="{field_name}"; '
                f'filename="{path.name}"\r\n'
            ).encode()
        )
        body.extend(
            f"Content-Type: {content_type}\r\n\r\n".encode()
        )

        with path.open("rb") as file:
            body.extend(file.read(self.max_size + 1))

        if len(body) > self.max_size + 65536:
            raise ValueError("Upload request exceeds size limit")

        body.extend(f"\r\n--{boundary}--\r\n".encode())

        url = (
            f"{self.client.BASE_URL}/bot"
            f"{self.client.token}/{method}"
        )

        request = urllib.request.Request(
            url,
            data=bytes(body),
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "User-Agent": "VeltoBot/1.0"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.client.timeout
            ) as response:
                result = json.loads(response.read().decode("utf-8"))

        except urllib.error.HTTPError as error:
            try:
                result = json.loads(error.read().decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                raise TelegramAPIError(
                    "Telegram file upload failed",
                    error.code
                ) from None

            raise TelegramAPIError(
                result.get("description", "File upload failed"),
                result.get("error_code", error.code)
            ) from None

        except urllib.error.URLError:
            raise ConnectionError(
                "Could not connect to Telegram API"
            ) from None

        if not isinstance(result, dict) or not result.get("ok"):
            raise TelegramAPIError(
                result.get("description", "File upload failed")
                if isinstance(result, dict)
                else "Invalid Telegram response",
                result.get("error_code")
                if isinstance(result, dict)
                else None
            )

        return result.get("result")

    def get_file(self, file_id):
        if not isinstance(file_id, str) or not file_id:
            raise ValueError("File ID is required")

        result = self.client.request(
            "getFile",
            {"file_id": file_id}
        )

        if not isinstance(result, dict):
            raise TelegramAPIError("Invalid file information")

        return result

    def download(self, file_id, destination):
        file_info = self.get_file(file_id)

        file_path = file_info.get("file_path")

        if not isinstance(file_path, str) or not file_path:
            raise TelegramAPIError("Telegram file path is missing")

        remote_path = Path(file_path)

        if remote_path.is_absolute() or ".." in remote_path.parts:
            raise TelegramAPIError("Invalid Telegram file path")

        if not file_info.get("file_size", 0) <= self.max_size:
            raise ValueError("File exceeds maximum allowed size")

        destination = Path(destination)

        if destination.exists() and destination.is_dir():
            raise ValueError("Destination must be a file path")

        destination.parent.mkdir(parents=True, exist_ok=True)

        url = (
            f"{self.client.BASE_URL}/file/bot"
            f"{self.client.token}/{file_path}"
        )

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "VeltoBot/1.0"}
        )

        temporary = destination.with_name(
            destination.name + ".velto-temp"
        )

        try:
            total = 0

            with urllib.request.urlopen(
                request,
                timeout=self.client.timeout
            ) as response:
                with temporary.open("wb") as output:
                    while True:
                        chunk = response.read(65536)

                        if not chunk:
                            break

                        total += len(chunk)

                        if total > self.max_size:
                            raise ValueError(
                                "Downloaded file exceeds size limit"
                            )

                        output.write(chunk)

            if not total:
                raise ValueError("Downloaded file is empty")

            os.replace(temporary, destination)

        finally:
            if temporary.exists():
                temporary.unlink()

        return destination
