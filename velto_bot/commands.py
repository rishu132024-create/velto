def send_reply(client, message, text, **options):
    if not isinstance(text, str) or not text:
        raise ValueError("Reply text is required")

    if not message or not message.chat_id:
        raise ValueError("Message chat ID is required")

    return client.send_message(
        message.chat_id,
        text,
        **options
    )


def create_help_text(commands):
    lines = ["Available commands:"]

    for command, description in commands.items():
        lines.append(f"/{command} - {description}")

    return "\n".join(lines)
