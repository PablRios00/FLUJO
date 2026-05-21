from __future__ import annotations

import time
from typing import Any, TypedDict
from uuid import UUID

from langgraph.graph import END, START, StateGraph
from sqlalchemy import select

from agents.classifier_agent import classify_message
from agents.decision_agent import decide_action
from agents.executor_agent import execute_action
from agents.extractor_agent import extract_entities
from api.websocket import emit_event_sync
from memory.vector_store import save_customer_interaction, search_customer_history
from models.database import (
    AgentResult,
    BusinessRule,
    Classification,
    Decision,
    Execution,
    ExtractedEntities,
    Message,
    MessageStatus,
    SessionLocal,
)
from models.schemas import ClassificationOut, DecisionOut, EntitiesOut, ExecutionOut


class FlowState(TypedDict, total=False):
    message_id: str
    raw_content: str
    sender_email: str
    sender_name: str | None
    subject: str | None
    classification: dict[str, Any]
    entities: dict[str, Any]
    decision: dict[str, Any]
    execution: dict[str, Any]
    customer_history: list[dict[str, Any]]
    active_rules: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    error: str | None
    started_at: float


def _json(model) -> dict[str, Any]:
    return model.model_dump(mode="json")


def _append_trace(state: FlowState, agent_name: str, input_data: dict, output_data: dict, duration_ms: int, confidence: float, reasoning: str) -> FlowState:
    state.setdefault("trace", []).append(
        {
            "agent_name": agent_name,
            "input_data": input_data,
            "output_data": output_data,
            "duration_ms": duration_ms,
            "confidence": confidence,
            "reasoning": reasoning,
        }
    )
    emit_event_sync(
        "agent_progress",
        {"message_id": state["message_id"], "agent_name": agent_name, "output": output_data, "duration_ms": duration_ms},
    )
    return state


def _fail(state: FlowState, exc: Exception) -> FlowState:
    state["error"] = str(exc)
    with SessionLocal() as db:
        message = db.get(Message, UUID(state["message_id"]))
        if message:
            message.status = MessageStatus.FAILED
            db.commit()
    emit_event_sync("message_failed", {"message_id": state.get("message_id"), "error": str(exc)})
    return state


def classify_node(state: FlowState) -> FlowState:
    try:
        with SessionLocal() as db:
            message = db.get(Message, UUID(state["message_id"]))
            if message:
                message.status = MessageStatus.PROCESSING
                db.commit()
        result, duration = classify_message(state["raw_content"])
        state["classification"] = _json(result)
        emit_event_sync("message_received", {"message_id": state["message_id"], "sender_email": state["sender_email"]})
        return _append_trace(state, "CLASSIFIER", {"raw_content": state["raw_content"]}, state["classification"], duration, result.confidence, result.reasoning)
    except Exception as exc:
        return _fail(state, exc)


def extract_node(state: FlowState) -> FlowState:
    if state.get("error"):
        return state
    try:
        result, duration = extract_entities(state["raw_content"], state["sender_email"])
        state["entities"] = _json(result)
        return _append_trace(state, "EXTRACTOR", {"raw_content": state["raw_content"], "sender_email": state["sender_email"]}, state["entities"], duration, 0.88, "Entidades estructuradas extraídas del mensaje.")
    except Exception as exc:
        return _fail(state, exc)


def fetch_memory_node(state: FlowState) -> FlowState:
    if state.get("error"):
        return state
    try:
        with SessionLocal() as db:
            state["customer_history"] = search_customer_history(db, state["sender_email"], state["raw_content"])
        return state
    except Exception as exc:
        return _fail(state, exc)


def load_rules_node(state: FlowState) -> FlowState:
    if state.get("error"):
        return state
    try:
        with SessionLocal() as db:
            rules = db.scalars(select(BusinessRule).where(BusinessRule.is_active.is_(True)).order_by(BusinessRule.priority.asc())).all()
            state["active_rules"] = [
                {
                    "id": str(rule.id),
                    "name": rule.name,
                    "description": rule.description,
                    "condition_category": rule.condition_category,
                    "condition_sentiment": rule.condition_sentiment,
                    "condition_urgency": rule.condition_urgency,
                    "condition_keywords": rule.condition_keywords or [],
                    "action_type": rule.action_type.value,
                    "priority": rule.priority,
                    "is_active": rule.is_active,
                }
                for rule in rules
            ]
        return state
    except Exception as exc:
        return _fail(state, exc)


def decide_node(state: FlowState) -> FlowState:
    if state.get("error"):
        return state
    try:
        classification = ClassificationOut.model_validate(state["classification"])
        entities = EntitiesOut.model_validate(state["entities"])
        result, duration = decide_action(classification, entities, state.get("active_rules", []), state.get("customer_history", []), state["raw_content"])
        state["decision"] = _json(result)
        return _append_trace(state, "DECISION", {"classification": state["classification"], "entities": state["entities"]}, state["decision"], duration, result.confidence, result.reasoning)
    except Exception as exc:
        return _fail(state, exc)


def execute_node(state: FlowState) -> FlowState:
    if state.get("error"):
        return state
    try:
        classification = ClassificationOut.model_validate(state["classification"])
        entities = EntitiesOut.model_validate(state["entities"])
        decision = DecisionOut.model_validate(state["decision"])
        result, duration = execute_action(state["message_id"], state["sender_email"], state.get("subject"), state["raw_content"], classification, entities, decision)
        state["execution"] = _json(result)
        return _append_trace(state, "EXECUTOR", {"decision": state["decision"]}, state["execution"], duration, 0.9, f"Acción ejecutada: {result.action_performed}.")
    except Exception as exc:
        return _fail(state, exc)


def save_results_node(state: FlowState) -> FlowState:
    if state.get("error"):
        return state
    try:
        with SessionLocal() as db:
            message = db.get(Message, UUID(state["message_id"]))
            if not message:
                raise ValueError("Mensaje no encontrado")
            classification = ClassificationOut.model_validate(state["classification"])
            entities = EntitiesOut.model_validate(state["entities"])
            decision = DecisionOut.model_validate(state["decision"])
            execution = ExecutionOut.model_validate(state["execution"])

            db.add(Classification(message_id=message.id, category=classification.category, confidence=classification.confidence, secondary_category=classification.secondary_category))
            db.add(
                ExtractedEntities(
                    message_id=message.id,
                    customer_name=entities.customer_name,
                    customer_email=entities.customer_email,
                    product_mentioned=entities.product_mentioned,
                    order_number=entities.order_number,
                    urgency_level=entities.urgency_level,
                    sentiment=entities.sentiment,
                    key_topics=entities.key_topics,
                )
            )
            db.add(Decision(message_id=message.id, action_type=decision.action_type, reasoning=decision.reasoning, confidence=decision.confidence, rule_triggered=decision.rule_triggered))
            db.add(
                Execution(
                    message_id=message.id,
                    action_performed=execution.action_performed,
                    email_sent=execution.email_sent,
                    slack_notified=execution.slack_notified,
                    db_updated=execution.db_updated,
                    response_draft=execution.response_draft,
                )
            )
            for item in state.get("trace", []):
                db.add(AgentResult(message_id=message.id, **item))
            if execution.db_updated:
                summary = f"{classification.category.value}: {decision.action_type.value}. Temas: {', '.join(entities.key_topics)}"
                save_customer_interaction(db, state["sender_email"], summary, decision.action_type.value)
            message.processing_time_ms = int((time.perf_counter() - state.get("started_at", time.perf_counter())) * 1000)
            message.status = MessageStatus.AWAITING_HUMAN if decision.action_type.value == "ESCALATE_HUMAN" else MessageStatus.COMPLETED
            db.commit()
        return state
    except Exception as exc:
        return _fail(state, exc)


def notify_websocket_node(state: FlowState) -> FlowState:
    if not state.get("error"):
        emit_event_sync("message_completed", {"message_id": state["message_id"], "classification": state.get("classification"), "decision": state.get("decision"), "execution": state.get("execution")})
        emit_event_sync("queue_update", {"changed": True})
    return state


def build_graph():
    graph = StateGraph(FlowState)
    graph.add_node("classify_node", classify_node)
    graph.add_node("extract_node", extract_node)
    graph.add_node("fetch_memory_node", fetch_memory_node)
    graph.add_node("load_rules_node", load_rules_node)
    graph.add_node("decide_node", decide_node)
    graph.add_node("execute_node", execute_node)
    graph.add_node("save_results_node", save_results_node)
    graph.add_node("notify_websocket_node", notify_websocket_node)
    graph.add_edge(START, "classify_node")
    graph.add_edge("classify_node", "extract_node")
    graph.add_edge("extract_node", "fetch_memory_node")
    graph.add_edge("fetch_memory_node", "load_rules_node")
    graph.add_edge("load_rules_node", "decide_node")
    graph.add_edge("decide_node", "execute_node")
    graph.add_edge("execute_node", "save_results_node")
    graph.add_edge("save_results_node", "notify_websocket_node")
    graph.add_edge("notify_websocket_node", END)
    return graph.compile()


compiled_graph = build_graph()


def run_message_graph(message: Message) -> dict:
    state: FlowState = {
        "message_id": str(message.id),
        "raw_content": message.raw_content,
        "sender_email": message.sender_email,
        "sender_name": message.sender_name,
        "subject": message.subject,
        "trace": [],
        "error": None,
        "started_at": time.perf_counter(),
    }
    return compiled_graph.invoke(state)
