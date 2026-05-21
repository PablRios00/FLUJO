from models.schemas import MessageIngest


def normalize_gmail_payload(payload: dict) -> MessageIngest:
    return MessageIngest(
        source="email",
        sender_email=payload.get("sender_email") or payload.get("from") or "unknown@example.com",
        sender_name=payload.get("sender_name"),
        subject=payload.get("subject"),
        raw_content=payload.get("raw_content") or payload.get("body") or "",
        webhook_secret=payload.get("webhook_secret"),
    )
