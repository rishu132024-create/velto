from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from velto_bot import Bot, ContentHandler, MessageHandler


bot = Bot(name="VeltoMessageBot")


def handle_text(message):
    return "Text received: " + message.text


def handle_photo(message):
    return "Photo received"


def handle_document(message):
    return "Document received: " + str(
        message.document.get("file_name", "Unknown")
    )


def handle_sticker(message):
    return "Sticker received"


def handle_location(message):
    return "Location received"


def handle_contact(message):
    return "Contact received"


bot.add_handler(MessageHandler(handle_text))

bot.add_handler(ContentHandler("photo", handle_photo))
bot.add_handler(ContentHandler("document", handle_document))
bot.add_handler(ContentHandler("sticker", handle_sticker))
bot.add_handler(ContentHandler("location", handle_location))
bot.add_handler(ContentHandler("contact", handle_contact))


updates = [
    {
        "update_id": 1,
        "message": {
            "message_id": 1,
            "chat": {"id": 1001},
            "text": "Hello Velto"
        }
    },
    {
        "update_id": 2,
        "message": {
            "message_id": 2,
            "chat": {"id": 1001},
            "photo": [
                {"file_id": "photo123"}
            ]
        }
    },
    {
        "update_id": 3,
        "message": {
            "message_id": 3,
            "chat": {"id": 1001},
            "document": {
                "file_name": "sample.pdf"
            }
        }
    },
    {
        "update_id": 4,
        "message": {
            "message_id": 4,
            "chat": {"id": 1001},
            "sticker": {
                "file_id": "sticker123"
            }
        }
    }
]


for result in bot.process_updates(updates):
    print(result)

