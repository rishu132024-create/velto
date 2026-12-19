import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from velto_bot import TelegramClient, TelegramFileManager


class TelegramFileTests(unittest.TestCase):

    def setUp(self):
        self.client = TelegramClient("test-token")
        self.manager = TelegramFileManager(self.client)

        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

        self.sample = self.folder / "sample.txt"
        self.sample.write_text("Hello Velto", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_manager_creation(self):
        self.assertEqual(
            self.manager.max_size,
            20 * 1024 * 1024
        )

    def test_invalid_max_size(self):
        with self.assertRaises(ValueError):
            TelegramFileManager(self.client, max_size=0)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            self.manager.upload(
                1001,
                self.folder / "missing.txt"
            )

    def test_empty_file(self):
        empty = self.folder / "empty.txt"
        empty.write_bytes(b"")

        with self.assertRaises(ValueError):
            self.manager.upload(1001, empty)

    def test_large_file(self):
        manager = TelegramFileManager(
            self.client,
            max_size=5
        )

        with self.assertRaises(ValueError):
            manager.upload(1001, self.sample)

    def test_invalid_file_type(self):
        with self.assertRaises(ValueError):
            self.manager.upload(
                1001,
                self.sample,
                file_type="video"
            )

    def test_invalid_caption(self):
        with self.assertRaises(ValueError):
            self.manager.upload(
                1001,
                self.sample,
                caption=123
            )

    def test_get_file(self):
        with patch.object(
            self.client,
            "request",
            return_value={"file_path": "documents/test.txt"}
        ):
            result = self.manager.get_file("file123")

        self.assertEqual(
            result["file_path"],
            "documents/test.txt"
        )

    def test_invalid_file_id(self):
        with self.assertRaises(ValueError):
            self.manager.get_file("")

    def test_invalid_remote_path(self):
        with patch.object(
            self.manager,
            "get_file",
            return_value={"file_path": "../secret.txt"}
        ):
            with self.assertRaises(Exception):
                self.manager.download(
                    "file123",
                    self.folder / "output.txt"
                )

    def test_download_file(self):
        with patch.object(
            self.manager,
            "get_file",
            return_value={
                "file_path": "documents/test.txt",
                "file_size": 11
            }
        ), patch(
            "velto_bot.files.urllib.request.urlopen"
        ) as mock_urlopen:

            response = MagicMock()
            response.read.side_effect = [
                b"Hello Velto",
                b""
            ]
            response.__enter__.return_value = response
            mock_urlopen.return_value = response

            destination = self.folder / "downloaded.txt"

            result = self.manager.download(
                "file123",
                destination
            )

        self.assertEqual(result, destination)
        self.assertEqual(
            destination.read_text(encoding="utf-8"),
            "Hello Velto"
        )

    def test_download_size_limit(self):
        manager = TelegramFileManager(
            self.client,
            max_size=5
        )

        with patch.object(
            manager,
            "get_file",
            return_value={
                "file_path": "documents/test.txt",
                "file_size": 10
            }
        ):
            with self.assertRaises(ValueError):
                manager.download(
                    "file123",
                    self.folder / "large.txt"
                )

    def test_upload_request(self):
        with patch(
            "velto_bot.files.urllib.request.urlopen"
        ) as mock_urlopen:

            response = MagicMock()
            response.read.return_value = json.dumps({
                "ok": True,
                "result": {
                    "document": {
                        "file_id": "uploaded123"
                    }
                }
            }).encode("utf-8")

            response.__enter__.return_value = response
            mock_urlopen.return_value = response

            result = self.manager.upload(
                1001,
                self.sample
            )

        self.assertEqual(
            result["document"]["file_id"],
            "uploaded123"
        )

    def test_download_rejects_directory(self):
        directory = self.folder / "directory"
        directory.mkdir()

        with patch.object(
            self.manager,
            "get_file",
            return_value={
                "file_path": "documents/test.txt",
                "file_size": 11
            }
        ):
            with self.assertRaises(ValueError):
                self.manager.download(
                    "file123",
                    directory
                )


if __name__ == "__main__":
    unittest.main()
