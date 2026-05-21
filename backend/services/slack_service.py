import httpx

from config.settings import get_settings
from models.schemas import ClassificationOut, DecisionOut, EntitiesOut


def notify_slack(message_id: str, classification: ClassificationOut, entities: EntitiesOut, decision: DecisionOut) -> bool:
    settings = get_settings()
    if not settings.slack_bot_token or not settings.slack_channel_id:
        return False
    emoji = {"LOW": ":large_blue_circle:", "MEDIUM": ":large_green_circle:", "HIGH": ":large_orange_circle:", "CRITICAL": ":rotating_light:"}.get(entities.urgency_level.value, ":grey_question:")
    dashboard_link = f"{settings.frontend_url}/messages/{message_id}"
    text = (
        f"{emoji} *FLUJO requiere atención*\n"
        f"*Categoría:* {classification.category.value}\n"
        f"*Urgencia:* {entities.urgency_level.value}\n"
        f"*Cliente:* {entities.customer_name or entities.customer_email}\n"
        f"*Acción:* {decision.action_type.value}\n"
        f"*Detalle:* {dashboard_link}"
    )
    try:
        response = httpx.post(
            "https://slack.com/api/chat.postMessage",
            headers={"Authorization": f"Bearer {settings.slack_bot_token}", "Content-Type": "application/json"},
            json={"channel": settings.slack_channel_id, "text": text},
            timeout=8,
        )
        return bool(response.json().get("ok"))
    except Exception:
        return False
