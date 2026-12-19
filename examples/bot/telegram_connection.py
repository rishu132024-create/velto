from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from velto_bot import TelegramClient, TelegramAPIError


token = os.environ.get("TELEGRAM_BOT_TOKEN")

if not token:
    raise RuntimeError(
        "Set TELEGRAM_BOT_TOKEN environment variable first"
    )

client = TelegramClient(token)

try:
    bot_info = client.get_me()

    print("Telegram connection successful")
    print("Bot name:", bot_info.get("first_name"))
    print("Bot username:", bot_info.get("username"))

except TelegramAPIError as error:
    print("Telegram API error:", error)

except ConnectionError as error:
    print("Connection error:", error)
