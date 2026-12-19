from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from velto_bot import (
    Bot,
    TelegramClient,
    CommandHandler,
    MessageHandler,
    UnknownCommandHandler,
    send_reply,
    create_help_text
)


bot = Bot(name="VeltoCommandBot")

command_descriptions = {
    "start": "Start the bot",
    "help": "Show available commands",
    "about": "About Velto Bot",
    "echo": "Repeat your message"
}


def start_command(message, args):
    return "Welcome to Velto Bot!"


def help_command(message, args):
    return create_help_text(command_descriptions)


def about_command(message, args):
    return "This bot is powered by Velto."


def echo_command(message, args):
    if not args:
        return "Usage: /echo your message"

    return " ".join(args)


def unknown_command(message, command):
    return f"Unknown command: {command}. Try /help"


def normal_message(message):
    return "You said: " + message.text


bot.add_handler(
    CommandHandler("start", start_command, "Start the bot")
)

bot.add_handler(
    CommandHandler("help", help_command, "Show help")
)

bot.add_handler(
    CommandHandler("about", about_command, "About the bot")
)

bot.add_handler(
    CommandHandler("echo", echo_command, "Repeat your message")
)

bot.add_handler(UnknownCommandHandler(unknown_command))
bot.add_handler(MessageHandler(normal_message))


token = os.environ.get("TELEGRAM_BOT_TOKEN")

if not token:
    raise RuntimeError("Set TELEGRAM_BOT_TOKEN first")

client = TelegramClient(token)

updates = client.get_updates()

for update_data in updates:
    result = bot.process_update(update_data)

    if result:
        message_data = (
            update_data.get("message")
            or update_data.get("edited_message")
        )

        if message_data:
            from velto_bot import Message

            message = Message.from_dict(message_data)

            send_reply(client, message, result)
            print("Reply sent:", result)
