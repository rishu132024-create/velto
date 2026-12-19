import unittest

from velto_bot import Bot, Message, Update
from velto_bot import CommandHandler, MessageHandler


class BotTests(unittest.TestCase):

    def setUp(self):
        self.bot = Bot(name="TestBot")

    def test_bot_creation(self):
        self.assertEqual(self.bot.name, "TestBot")

    def test_add_handler(self):
        handler = MessageHandler(lambda message: "OK")
        self.bot.add_handler(handler)
        self.assertEqual(self.bot.handler_count(), 1)

    def test_invalid_handler(self):
        with self.assertRaises(TypeError):
            self.bot.add_handler("invalid")

    def test_message_creation(self):
        message = Message(chat_id=10, text="Hello")
        self.assertEqual(message.chat_id, 10)
        self.assertEqual(message.text, "Hello")

    def test_message_from_dict(self):
        data = {
            "chat": {"id": 10},
            "from": {"id": 20, "username": "test"},
            "text": "Hello"
        }

        message = Message.from_dict(data)

        self.assertEqual(message.chat_id, 10)
        self.assertEqual(message.user_id, 20)
        self.assertEqual(message.username, "test")

    def test_update_from_dict(self):
        data = {
            "update_id": 1,
            "message": {
                "chat": {"id": 10},
                "text": "Hello"
            }
        }

        update = Update.from_dict(data)

        self.assertEqual(update.update_id, 1)
        self.assertEqual(update.message.text, "Hello")

    def test_command_handler(self):
        handler = CommandHandler("start", lambda message, args: "Started")
        message = Message(chat_id=10, text="/start")

        self.assertTrue(handler.check(message))
        self.assertEqual(handler.handle(message), "Started")

    def test_command_arguments(self):
        handler = CommandHandler(
            "say",
            lambda message, args: args
        )

        message = Message(chat_id=10, text="/say hello velto")

        self.assertEqual(
            handler.handle(message),
            ["hello", "velto"]
        )

    def test_command_with_username(self):
        handler = CommandHandler("start", lambda message, args: True)
        message = Message(chat_id=10, text="/start@VeltoBot")

        self.assertTrue(handler.check(message))

    def test_message_handler(self):
        handler = MessageHandler(lambda message: message.text)
        message = Message(chat_id=10, text="Hello")

        self.assertTrue(handler.check(message))
        self.assertEqual(handler.handle(message), "Hello")

    def test_process_update(self):
        self.bot.add_handler(
            CommandHandler("start", lambda message, args: "Welcome")
        )

        update = {
            "update_id": 1,
            "message": {
                "chat": {"id": 10},
                "text": "/start"
            }
        }

        self.assertEqual(self.bot.process_update(update), "Welcome")

    def test_unknown_command(self):
        self.bot.add_handler(
            CommandHandler("start", lambda message, args: "Welcome")
        )

        update = Update(
            update_id=1,
            message=Message(chat_id=10, text="/unknown")
        )

        self.assertIsNone(self.bot.process_update(update))

    def test_process_updates(self):
        self.bot.add_handler(
            MessageHandler(lambda message: message.text)
        )

        updates = [
            Update(1, Message(10, "One")),
            Update(2, Message(10, "Two"))
        ]

        self.assertEqual(
            self.bot.process_updates(updates),
            ["One", "Two"]
        )

    def test_edited_message(self):
        data = {
            "update_id": 2,
            "edited_message": {
                "chat": {"id": 10},
                "text": "Edited"
            }
        }

        update = Update.from_dict(data)

        self.assertEqual(update.message.text, "Edited")


if __name__ == "__main__":
    unittest.main()
