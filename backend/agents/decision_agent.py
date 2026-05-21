import time

from models.database import ActionType
from models.schemas import ClassificationOut, DecisionOut, EntitiesOut

from .llm import structured_completion


SYSTEM_PROMPT = """Eres un agente de decisión para automatización de soporte empresarial.
Usa clasificación, entidades, reglas activas e historial semántico del cliente para elegir la acción más adecuada.
Prioriza seguridad: quejas críticas o baja confianza deben escalarse a humano."""


def _rule_matches(rule: dict, classification: ClassificationOut, entities: EntitiesOut, content: str) -> bool:
    if rule.get("condition_category") and rule["condition_category"] != classification.category.value:
        return False
    if rule.get("condition_sentiment") and rule["condition_sentiment"] != entities.sentiment.value:
        return False
    if rule.get("condition_urgency") and rule["condition_urgency"] != entities.urgency_level.value:
        return False
    keywords = [k.lower() for k in rule.get("condition_keywords") or []]
    if keywords and not any(keyword in content.lower() for keyword in keywords):
        return False
    return True


def _heuristic(classification: ClassificationOut, entities: EntitiesOut, rules: list[dict], history: list[dict], content: str) -> DecisionOut:
    for rule in sorted(rules, key=lambda item: item.get("priority", 100)):
        if rule.get("is_active", True) and _rule_matches(rule, classification, entities, content):
            return DecisionOut(
                action_type=ActionType(rule["action_type"]),
                reasoning=f"La regla activa '{rule['name']}' coincide con las condiciones del mensaje.",
                confidence=0.92,
                rule_triggered=rule["name"],
            )
    if classification.category.value == "SPAM":
        return DecisionOut(action_type=ActionType.IGNORE, reasoning="El mensaje se clasificó como spam y no requiere operación de negocio.", confidence=0.9)
    if entities.urgency_level.value in {"HIGH", "CRITICAL"} or entities.sentiment.value == "VERY_NEGATIVE" or classification.confidence < 0.7:
        return DecisionOut(action_type=ActionType.ESCALATE_HUMAN, reasoning="La urgencia, el sentimiento o la confianza recomiendan revisión humana.", confidence=0.86)
    if classification.category.value in {"TECHNICAL_SUPPORT", "COMPLAINT"}:
        return DecisionOut(action_type=ActionType.CREATE_TICKET, reasoning="El caso requiere seguimiento formal y registro de resolución.", confidence=0.82)
    return DecisionOut(action_type=ActionType.AUTO_REPLY, reasoning=f"Solicitud estándar con {len(history)} interacciones previas relevantes; puede responderse automáticamente.", confidence=0.84)


def decide_action(
    classification: ClassificationOut,
    entities: EntitiesOut,
    active_rules: list[dict],
    customer_history: list[dict],
    raw_content: str,
) -> tuple[DecisionOut, int]:
    started = time.perf_counter()
    exact_rule = next((rule for rule in sorted(active_rules, key=lambda item: item.get("priority", 100)) if rule.get("is_active", True) and _rule_matches(rule, classification, entities, raw_content)), None)
    if exact_rule:
        duration = int((time.perf_counter() - started) * 1000)
        return DecisionOut(
            action_type=ActionType(exact_rule["action_type"]),
            reasoning=f"La regla activa '{exact_rule['name']}' coincide con este caso.",
            confidence=0.94,
            rule_triggered=exact_rule["name"],
        ), duration
    result = structured_completion(
        SYSTEM_PROMPT,
        f"""Clasificación: {classification.model_dump()}
Entidades: {entities.model_dump()}
Historial del cliente: {customer_history}
Reglas activas: {active_rules}
Mensaje original: {raw_content}""",
        DecisionOut,
    )
    duration = int((time.perf_counter() - started) * 1000)
    return result or _heuristic(classification, entities, active_rules, customer_history, raw_content), duration
