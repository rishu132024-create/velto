from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from velto_bot import (
    TelegramClient,
    InlineKeyboard,
    InlineKeyboardButton,
    CallbackQuery,
    CallbackHandler,
    CallbackRouter
)


keyboard = InlineKeyboard()

keyboard.add_row(
    InlineKeyboardButton(
        "About Velto",
        callback_data="about"
    ),
    InlineKeyboardButton(
        "Help",
        callback_data="help"
    )
)

keyboard.add_row(
    InlineKeyboardButton(
        "Visit Website",
        url="https://example.com"
    )
)


def about_callback(query):
    return "Velto is a programming language."


def help_callback(query):
    return "Available buttons: About and Help."


router = CallbackRouter()

router.add_handler(
    CallbackHandler(about_callback, pattern="about")
)

router.add_handler(
    CallbackHandler(help_callback, pattern="help")
)


token = os.environ.get("TELEGRAM_BOT_TOKEN")

if not token:
    raise RuntimeError("Set TELEGRAM_BOT_TOKEN first")

client = TelegramClient(token)

chat_id = os.environ.get("TELEGRAM_CHAT_ID")

if not chat_id:
    raise RuntimeError("Set TELEGRAM_CHAT_ID first")

client.send_message(
    chat_id,
    "Choose an option:",
    reply_markup=keyboard
)

print("Inline keyboard sent.")

updates = client.get_updates(
    timeout=10,
    allowed_updates=["callback_query"]
)

for update in updates:
    query_data = update.get("callback_query")

    if not query_data:
        continue

    query = CallbackQuery.from_dict(query_data)
    result = router.dispatch(query)

    if result is None:
        result = "Unknown button"

    client.answer_callback_query(
        query.id,
        text=result,
        show_alert=False
    )

    print("Button clicked:", query.data)
