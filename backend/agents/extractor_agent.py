import re
import time

from models.database import Sentiment, UrgencyLevel
from models.schemas import EntitiesOut

from .llm import structured_completion


SYSTEM_PROMPT = """Eres un extractor de entidades de mensajes de negocio.
Extrae datos estructurados e infiere urgencia y sentimiento cuando sea razonable.
Devuelve JSON ajustado al esquema."""


def _guess_name(sender_email: str, content: str) -> str | None:
    match = re.search(r"(?:soy|saludos,?|atentamente,?)\s+([A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ]+)?)", content)
    if match:
        return match.group(1)
    local = sender_email.split("@")[0].replace(".", " ").replace("_", " ").strip()
    return local.title() if local else None


def _heuristic(raw_content: str, sender_email: str) -> EntitiesOut:
    text = raw_content.lower()
    order = re.search(r"\b(?:ord|order|pedido|ref)[-:\s]*([a-z0-9-]{4,})\b", raw_content, re.I)
    product = None
    for candidate in ["Plan Pro", "API", "Dashboard", "CRM", "Enterprise", "Starter"]:
        if candidate.lower() in text:
            product = candidate
            break
    urgency = UrgencyLevel.CRITICAL if any(w in text for w in ["caído", "producción", "crítico"]) else UrgencyLevel.HIGH if any(w in text for w in ["urgente", "bloqueado", "reembolso"]) else UrgencyLevel.MEDIUM
    sentiment = Sentiment.VERY_NEGATIVE if any(w in text for w in ["exijo", "fatal", "decepcionado"]) else Sentiment.NEGATIVE if any(w in text for w in ["problema", "fallo", "queja", "error"]) else Sentiment.POSITIVE if any(w in text for w in ["gracias", "genial", "interesa"]) else Sentiment.NEUTRAL
    topics = [word for word in ["facturación", "login", "api", "reembolso", "precio", "bug", "demo", "integración"] if word in text]
    return EntitiesOut(
        customer_name=_guess_name(sender_email, raw_content),
        customer_email=sender_email,
        product_mentioned=product,
        order_number=order.group(1) if order else None,
        urgency_level=urgency,
        sentiment=sentiment,
        key_topics=topics[:6] or ["mensaje general"],
    )


def extract_entities(raw_content: str, sender_email: str) -> tuple[EntitiesOut, int]:
    started = time.perf_counter()
    result = structured_completion(
        SYSTEM_PROMPT,
        f"Email del remitente: {sender_email}\nMensaje:\n{raw_content}",
        EntitiesOut,
    )
    duration = int((time.perf_counter() - started) * 1000)
    return result or _heuristic(raw_content, sender_email), duration
