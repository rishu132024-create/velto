import unittest
from unittest.mock import MagicMock

from velto_bot import (
    Message,
    CommandHandler,
    MessageHandler,
    UnknownCommandHandler,
    send_reply,
    create_help_text
)


class CommandTests(unittest.TestCase):

    def setUp(self):
        self.message = Message(
            chat_id=1001,
            text="/start"
        )

    def test_start_command(self):
        handler = CommandHandler(
            "start",
            lambda message, args: "Welcome"
        )

        self.assertTrue(handler.check(self.message))
        self.assertEqual(handler.handle(self.message), "Welcome")

    def test_command_arguments(self):
        handler = CommandHandler(
            "echo",
            lambda message, args: " ".join(args)
        )

        message = Message(
            chat_id=1001,
            text="/echo Hello Velto"
        )

        self.assertEqual(
            handler.handle(message),
            "Hello Velto"
        )

    def test_command_username(self):
        handler = CommandHandler(
            "start",
            lambda message, args: "OK"
        )

        message = Message(
            chat_id=1001,
            text="/start@VeltoBot"
        )

        self.assertTrue(handler.check(message))

    def test_command_case_insensitive(self):
        handler = CommandHandler(
            "start",
            lambda message, args: "OK"
        )

        message = Message(
            chat_id=1001,
            text="/START"
        )

        self.assertTrue(handler.check(message))

    def test_wrong_command(self):
        handler = CommandHandler(
            "start",
            lambda message, args: "OK"
        )

        message = Message(
            chat_id=1001,
            text="/help"
        )

        self.assertFalse(handler.check(message))

    def test_invalid_command(self):
        with self.assertRaises(ValueError):
            CommandHandler("", lambda message, args: None)

    def test_invalid_callback(self):
        with self.assertRaises(ValueError):
            CommandHandler("start", "invalid")

    def test_message_handler_ignores_commands(self):
        handler = MessageHandler(
            lambda message: message.text
        )

        self.assertFalse(handler.check(self.message))

    def test_message_handler_accepts_text(self):
        handler = MessageHandler(
            lambda message: message.text
        )

        message = Message(
            chat_id=1001,
            text="Hello"
        )

        self.assertTrue(handler.check(message))

    def test_unknown_command(self):
        handler = UnknownCommandHandler(
            lambda message, command: "Unknown: " + command
        )

        message = Message(
            chat_id=1001,
            text="/unknown"
        )

        self.assertTrue(handler.check(message))
        self.assertEqual(
            handler.handle(message),
            "Unknown: /unknown"
        )

    def test_help_text(self):
        result = create_help_text({
            "start": "Start bot",
            "help": "Show help"
        })

        self.assertIn("/start - Start bot", result)
        self.assertIn("/help - Show help", result)

    def test_send_reply(self):
        client = MagicMock()
        client.send_message.return_value = {"ok": True}

        result = send_reply(
            client,
            self.message,
            "Hello"
        )

        client.send_message.assert_called_once_with(
            1001,
            "Hello"
        )

        self.assertEqual(result, {"ok": True})

    def test_empty_reply(self):
        with self.assertRaises(ValueError):
            send_reply(
                MagicMock(),
                self.message,
                ""
            )

    def test_invalid_chat_id(self):
        message = Message(chat_id=0, text="Hello")

        with self.assertRaises(ValueError):
            send_reply(
                MagicMock(),
                message,
                "Reply"
            )


if __name__ == "__main__":
    unittest.main()
