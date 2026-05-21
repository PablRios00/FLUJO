import time

from models.database import ActionType
from models.schemas import ClassificationOut, DecisionOut, EntitiesOut, ExecutionOut
from services.resend_service import send_reply_email
from services.slack_service import notify_slack


def _draft_response(classification: ClassificationOut, entities: EntitiesOut, raw_content: str) -> str:
    name = entities.customer_name or "cliente"
    if entities.sentiment.value in {"NEGATIVE", "VERY_NEGATIVE"}:
        opener = f"Hola {name}, lamentamos la experiencia y entendemos la urgencia de resolverlo."
    elif classification.category.value == "COMMERCIAL_INQUIRY":
        opener = f"Hola {name}, gracias por tu interés en FLUJO."
    else:
        opener = f"Hola {name}, gracias por contactar con el equipo de FLUJO."
    return (
        f"{opener}\n\n"
        "Hemos recibido tu mensaje y nuestro sistema ha identificado los datos clave para darte seguimiento. "
        "Si necesitamos más información, una persona del equipo te contactará directamente.\n\n"
        "Un saludo,\nEquipo FLUJO"
    )


def execute_action(
    message_id: str,
    sender_email: str,
    subject: str | None,
    raw_content: str,
    classification: ClassificationOut,
    entities: EntitiesOut,
    decision: DecisionOut,
) -> tuple[ExecutionOut, int]:
    started = time.perf_counter()
    email_sent = False
    slack_notified = False
    db_updated = decision.action_type != ActionType.IGNORE
    response_draft = None
    performed: list[str] = []

    if decision.action_type == ActionType.AUTO_REPLY:
        response_draft = _draft_response(classification, entities, raw_content)
        email_sent = send_reply_email(sender_email, f"Re: {subject or 'Tu mensaje a FLUJO'}", response_draft)
        performed.append("AUTO_REPLY")
    elif decision.action_type == ActionType.ESCALATE_HUMAN:
        performed.append("ESCALATE_HUMAN")
    elif decision.action_type == ActionType.CREATE_TICKET:
        performed.append("CREATE_TICKET")
    elif decision.action_type == ActionType.UPDATE_CRM:
        performed.append("UPDATE_CRM")
    else:
        performed.append("IGNORE")

    if entities.urgency_level.value in {"HIGH", "CRITICAL"} or decision.action_type == ActionType.ESCALATE_HUMAN:
        slack_notified = notify_slack(message_id, classification, entities, decision)
        if slack_notified:
            performed.append("SLACK_NOTIFY")

    if db_updated:
        performed.append("UPDATE_CRM_MEMORY")

    duration = int((time.perf_counter() - started) * 1000)
    return ExecutionOut(
        action_performed=" + ".join(performed),
        email_sent=email_sent,
        slack_notified=slack_notified,
        db_updated=db_updated,
        response_draft=response_draft,
    ), duration
