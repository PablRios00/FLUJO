from config.settings import get_settings


def send_reply_email(to_email: str, subject: str, body: str) -> bool:
    settings = get_settings()
    if not settings.resend_api_key:
        return False
    try:
        import resend

        resend.api_key = settings.resend_api_key
        resend.Emails.send(
            {
                "from": settings.demo_email_address,
                "to": [to_email],
                "subject": subject,
                "text": body,
            }
        )
        return True
    except Exception:
        return False
