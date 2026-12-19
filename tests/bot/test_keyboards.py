import unittest
from unittest.mock import patch, MagicMock

from velto_bot import (
    InlineKeyboard,
    InlineKeyboardButton,
    CallbackQuery,
    CallbackHandler,
    CallbackRouter,
    TelegramClient
)


class KeyboardTests(unittest.TestCase):

    def test_button_creation(self):
        button = InlineKeyboardButton(
            "Help",
            callback_data="help"
        )

        self.assertEqual(button.text, "Help")

    def test_callback_button_dict(self):
        button = InlineKeyboardButton(
            "Help",
            callback_data="help"
        )

        self.assertEqual(
            button.to_dict(),
            {
                "text": "Help",
                "callback_data": "help"
            }
        )

    def test_url_button(self):
        button = InlineKeyboardButton(
            "Website",
            url="https://example.com"
        )

        self.assertEqual(
            button.to_dict()["url"],
            "https://example.com"
        )

    def test_invalid_button(self):
        with self.assertRaises(ValueError):
            InlineKeyboardButton("Help")

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            InlineKeyboardButton(
                "Website",
                url="javascript:alert(1)"
            )

    def test_callback_data_size(self):
        with self.assertRaises(ValueError):
            InlineKeyboardButton(
                "Large",
                callback_data="x" * 65
            )

    def test_keyboard_add_row(self):
        keyboard = InlineKeyboard()

        keyboard.add_row(
            InlineKeyboardButton("A", callback_data="a"),
            InlineKeyboardButton("B", callback_data="b")
        )

        self.assertEqual(len(keyboard.rows), 1)

    def test_keyboard_dict(self):
        keyboard = InlineKeyboard()

        keyboard.add_row(
            InlineKeyboardButton("Help", callback_data="help")
        )

        result = keyboard.to_dict()

        self.assertEqual(
            result["inline_keyboard"][0][0]["callback_data"],
            "help"
        )

    def test_empty_keyboard(self):
        with self.assertRaises(ValueError):
            InlineKeyboard().to_dict()

    def test_invalid_row(self):
        with self.assertRaises(TypeError):
            InlineKeyboard().add_row("invalid")

    def test_callback_query(self):
        query = CallbackQuery.from_dict({
            "id": "query123",
            "from": {"id": 100},
            "data": "help"
        })

        self.assertEqual(query.id, "query123")
        self.assertEqual(query.user_id, 100)
        self.assertEqual(query.data, "help")

    def test_callback_router(self):
        router = CallbackRouter()

        router.add_handler(
            CallbackHandler(
                lambda query: "Help selected",
                pattern="help"
            )
        )

        query = CallbackQuery(
            callback_id="123",
            data="help"
        )

        self.assertEqual(
            router.dispatch(query),
            "Help selected"
        )

    def test_unknown_callback(self):
        router = CallbackRouter()

        query = CallbackQuery(
            callback_id="123",
            data="unknown"
        )

        self.assertIsNone(router.dispatch(query))

    def test_invalid_callback_handler(self):
        with self.assertRaises(ValueError):
            CallbackHandler("invalid")

    @patch("velto_bot.telegram.urllib.request.urlopen")
    def test_send_message_with_keyboard(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = (
            b'{"ok":true,"result":{"message_id":10}}'
        )
        response.__enter__.return_value = response
        mock_urlopen.return_value = response

        client = TelegramClient("test-token")
        keyboard = InlineKeyboard()

        keyboard.add_row(
            InlineKeyboardButton(
                "Help",
                callback_data="help"
            )
        )

        result = client.send_message(
            1001,
            "Choose:",
            reply_markup=keyboard
        )

        self.assertEqual(result["message_id"], 10)

    @patch.object(TelegramClient, "request")
    def test_answer_callback_query(self, mock_request):
        client = TelegramClient("test-token")

        client.answer_callback_query(
            "query123",
            text="Selected"
        )

        mock_request.assert_called_once_with(
            "answerCallbackQuery",
            {
                "callback_query_id": "query123",
                "show_alert": False,
                "text": "Selected"
            }
        )

    @patch.object(TelegramClient, "request")
    def test_invalid_callback_query_id(self, mock_request):
        client = TelegramClient("test-token")

        with self.assertRaises(ValueError):
            client.answer_callback_query("")

        mock_request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
