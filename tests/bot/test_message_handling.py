import unittest

from velto_bot import (
    Bot,
    Message,
    Update,
    ContentHandler,
    MessageHandler
)


class MessageHandlingTests(unittest.TestCase):

    def setUp(self):
        self.bot = Bot()

    def test_text_message(self):
        message = Message.from_dict({
            "chat": {"id": 10},
            "text": "Hello"
        })

        self.assertEqual(message.message_type, "text")

    def test_photo_message(self):
        message = Message.from_dict({
            "chat": {"id": 10},
            "photo": [{"file_id": "123"}]
        })

        self.assertEqual(message.message_type, "photo")

    def test_document_message(self):
        message = Message.from_dict({
            "chat": {"id": 10},
            "document": {"file_name": "test.pdf"}
        })

        self.assertEqual(message.message_type, "document")

    def test_sticker_message(self):
        message = Message.from_dict({
            "chat": {"id": 10},
            "sticker": {"file_id": "123"}
        })

        self.assertEqual(message.message_type, "sticker")

    def test_location_message(self):
        message = Message.from_dict({
            "chat": {"id": 10},
            "location": {
                "latitude": 10.5,
                "longitude": 76.2
            }
        })

        self.assertEqual(message.message_type, "location")

    def test_contact_message(self):
        message = Message.from_dict({
            "chat": {"id": 10},
            "contact": {"phone_number": "123456"}
        })

        self.assertEqual(message.message_type, "contact")

    def test_unknown_message(self):
        message = Message.from_dict({
            "chat": {"id": 10}
        })

        self.assertEqual(message.message_type, "unknown")

    def test_message_id(self):
        message = Message.from_dict({
            "message_id": 25,
            "chat": {"id": 10},
            "text": "Test"
        })

        self.assertEqual(message.message_id, 25)

    def test_content_handler(self):
        handler = ContentHandler(
            "photo",
            lambda message: "Photo OK"
        )

        message = Message(
            chat_id=10,
            photo=[{"file_id": "123"}]
        )

        self.assertTrue(handler.check(message))
        self.assertEqual(handler.handle(message), "Photo OK")

    def test_content_handler_wrong_type(self):
        handler = ContentHandler(
            "photo",
            lambda message: "Photo OK"
        )

        message = Message(chat_id=10, text="Hello")

        self.assertFalse(handler.check(message))

    def test_invalid_content_type(self):
        with self.assertRaises(ValueError):
            ContentHandler("video", lambda message: None)

    def test_message_handler(self):
        handler = MessageHandler(
            lambda message: message.text
        )

        message = Message(chat_id=10, text="Hello")

        self.assertTrue(handler.check(message))
        self.assertEqual(handler.handle(message), "Hello")

    def test_bot_process_photo(self):
        self.bot.add_handler(
            ContentHandler(
                "photo",
                lambda message: "Photo received"
            )
        )

        update = {
            "update_id": 1,
            "message": {
                "chat": {"id": 10},
                "photo": [{"file_id": "123"}]
            }
        }

        self.assertEqual(
            self.bot.process_update(update),
            "Photo received"
        )

    def test_bot_process_document(self):
        self.bot.add_handler(
            ContentHandler(
                "document",
                lambda message: message.document["file_name"]
            )
        )

        update = Update(
            update_id=2,
            message=Message(
                chat_id=10,
                document={"file_name": "test.pdf"}
            )
        )

        self.assertEqual(
            self.bot.process_update(update),
            "test.pdf"
        )

    def test_empty_photo_is_unknown(self):
        message = Message(
            chat_id=10,
            photo=[]
        )

        self.assertEqual(message.message_type, "unknown")


if __name__ == "__main__":
    unittest.main()
