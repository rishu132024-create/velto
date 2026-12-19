from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from velto_bot import TelegramClient, TelegramFileManager


token = os.environ.get("TELEGRAM_BOT_TOKEN")
chat_id = os.environ.get("TELEGRAM_CHAT_ID")

if not token or not chat_id:
    raise RuntimeError("Set Telegram token and chat ID first")

client = TelegramClient(token)
files = TelegramFileManager(client)

sample_file = ROOT / "examples" / "bot" / "files" / "sample.txt"

sample_file.parent.mkdir(parents=True, exist_ok=True)

if not sample_file.exists():
    sample_file.write_text(
        "Hello from Velto Bot!",
        encoding="utf-8"
    )

uploaded = files.upload(
    chat_id,
    sample_file,
    file_type="document",
    caption="Uploaded using Velto"
)

print("Upload successful")

document = uploaded.get("document", {})

if document.get("file_id"):
    downloaded_path = files.download(
        document["file_id"],
        sample_file.parent / "downloaded_sample.txt"
    )

    print("Download successful:", downloaded_path)
else:
    print("Telegram did not return a document file ID")
