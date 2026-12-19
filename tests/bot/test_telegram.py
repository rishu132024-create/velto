import json
import unittest
from unittest.mock import patch, MagicMock

from velto_bot import TelegramClient, TelegramAPIError


class TelegramClientTests(unittest.TestCase):

    def setUp(self):
        self.client = TelegramClient("test-token")

    def mock_response(self, data):
        response = MagicMock()
        response.read.return_value = json.dumps(data).encode("utf-8")
        response.__enter__.return_value = response
        return response

    def test_client_creation(self):
        self.assertEqual(self.client.token, "test-token")

    def test_empty_token(self):
        with self.assertRaises(ValueError):
            TelegramClient("")

    def test_invalid_timeout(self):
        with self.assertRaises(ValueError):
            TelegramClient("test-token", timeout=0)

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_get_me(self, mock_urlopen):
        mock_urlopen.return_value = self.mock_response({
            "ok": True,
            "result": {
                "id": 123,
                "first_name": "VeltoBot",
                "username": "velto_test_bot"
            }
        })

        result = self.client.get_me()

        self.assertEqual(result["username"], "velto_test_bot")

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_send_message(self, mock_urlopen):
        mock_urlopen.return_value = self.mock_response({
            "ok": True,
            "result": {
                "message_id": 10,
                "text": "Hello"
            }
        })

        result = self.client.send_message(1001, "Hello")

        self.assertEqual(result["text"], "Hello")

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_get_updates(self, mock_urlopen):
        mock_urlopen.return_value = self.mock_response({
            "ok": True,
            "result": [
                {"update_id": 1}
            ]
        })

        result = self.client.get_updates(offset=2, timeout=5)

        self.assertEqual(result[0]["update_id"], 1)

    def test_invalid_message(self):
        with self.assertRaises(ValueError):
            self.client.send_message(1001, "")

    def test_invalid_chat_id(self):
        with self.assertRaises(ValueError):
            self.client.send_message(None, "Hello")

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_api_error(self, mock_urlopen):
        mock_urlopen.return_value = self.mock_response({
            "ok": False,
            "error_code": 401,
            "description": "Unauthorized"
        })

        with self.assertRaises(TelegramAPIError):
            self.client.get_me()

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_invalid_api_method(self, mock_urlopen):
        with self.assertRaises(ValueError):
            self.client.request("../invalid")

        mock_urlopen.assert_not_called()

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_send_message_options(self, mock_urlopen):
        mock_urlopen.return_value = self.mock_response({
            "ok": True,
            "result": {"message_id": 11}
        })

        result = self.client.send_message(
            1001,
            "Hello",
            disable_notification=True
        )

        self.assertEqual(result["message_id"], 11)

    def test_invalid_update_timeout(self):
        with self.assertRaises(ValueError):
            self.client.get_updates(timeout=-1)


if __name__ == "__main__":
    unittest.main()
