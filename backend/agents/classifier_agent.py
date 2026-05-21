import re
import time

from models.database import MessageCategory
from models.schemas import ClassificationOut

from .llm import structured_completion


SYSTEM_PROMPT = """Eres un clasificador experto de mensajes de soporte empresarial.
Analiza el mensaje y determina su categoría. Sé preciso y devuelve siempre JSON estructurado.
Categorías:
- TECHNICAL_SUPPORT: problemas técnicos, bugs, errores, el producto no funciona
- COMMERCIAL_INQUIRY: precios, planes, características antes de comprar
- COMPLAINT: quejas, experiencia negativa, reembolso
- SPAM: publicidad no solicitada o irrelevante
- URGENT: requiere atención inmediata
- OTHER: no encaja en las anteriores"""


def _heuristic(content: str) -> ClassificationOut:
    text = content.lower()
    if re.search(r"\b(urgente|inmediato|critical|crítico|caído|bloqueado|asap)\b", text):
        return ClassificationOut(category=MessageCategory.URGENT, confidence=0.84, reasoning="El mensaje contiene señales explícitas de urgencia.")
    if re.search(r"\b(error|bug|fallo|no funciona|problema|login|api|crash|500)\b", text):
        return ClassificationOut(category=MessageCategory.TECHNICAL_SUPPORT, secondary_category="technical_issue", confidence=0.82, reasoning="El contenido describe un problema técnico o fallo de producto.")
    if re.search(r"\b(precio|plan|demo|comprar|presupuesto|features|características)\b", text):
        return ClassificationOut(category=MessageCategory.COMMERCIAL_INQUIRY, confidence=0.8, reasoning="El mensaje pregunta por opciones comerciales o de compra.")
    if re.search(r"\b(reembolso|queja|cancelar|decepcionado|mala experiencia|cargo duplicado)\b", text):
        return ClassificationOut(category=MessageCategory.COMPLAINT, confidence=0.83, reasoning="El remitente expresa una queja o solicita compensación.")
    if re.search(r"\b(seo|casino|crypto|oferta exclusiva|marketing)\b", text):
        return ClassificationOut(category=MessageCategory.SPAM, confidence=0.78, reasoning="El mensaje parece promocional o irrelevante para soporte.")
    return ClassificationOut(category=MessageCategory.OTHER, confidence=0.62, reasoning="No hay señales suficientes para asignar una categoría especializada.")


def classify_message(raw_content: str) -> tuple[ClassificationOut, int]:
    started = time.perf_counter()
    result = structured_completion(
        SYSTEM_PROMPT,
        f"""Clasifica este mensaje. Incluye un razonamiento breve y operativo.

Ejemplos:
Mensaje: "No puedo acceder al panel, aparece error 500" -> TECHNICAL_SUPPORT
Mensaje: "¿Cuánto cuesta el Plan Pro?" -> COMMERCIAL_INQUIRY
Mensaje: "Me habéis cobrado dos veces, exijo reembolso" -> COMPLAINT
Mensaje: "Compra tráfico SEO barato" -> SPAM
Mensaje: "Producción caída, necesitamos ayuda ya" -> URGENT

Mensaje real:
{raw_content}""",
        ClassificationOut,
    )
    duration = int((time.perf_counter() - started) * 1000)
    return result or _heuristic(raw_content), duration
