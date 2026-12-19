from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from velto_bot import Bot, CommandHandler, MessageHandler


bot = Bot(name="VeltoDemoBot")


def start_command(message, args):
    return {
        "chat_id": message.chat_id,
        "reply": "Welcome to Velto Bot!"
    }


def help_command(message, args):
    return {
        "chat_id": message.chat_id,
        "reply": "Available commands: /start, /help"
    }


def text_message(message):
    return {
        "chat_id": message.chat_id,
        "reply": "You said: " + message.text
    }


bot.add_handler(CommandHandler("start", start_command))
bot.add_handler(CommandHandler("help", help_command))
bot.add_handler(MessageHandler(text_message))


updates = [
    {
        "update_id": 1,
        "message": {
            "chat": {"id": 1001},
            "from": {"id": 2001, "username": "user"},
            "text": "/start"
        }
    },
    {
        "update_id": 2,
        "message": {
            "chat": {"id": 1001},
            "from": {"id": 2001},
            "text": "Hello Velto"
        }
    },
    {
        "update_id": 3,
        "message": {
            "chat": {"id": 1001},
            "from": {"id": 2001},
            "text": "/help"
        }
    }
]


for result in bot.process_updates(updates):
    print(result)
