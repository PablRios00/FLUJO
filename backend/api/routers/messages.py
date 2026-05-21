from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from config.settings import get_settings
from models.database import Classification, Message, MessageCategory, MessageStatus, get_db
from models.schemas import MessageDetail, MessageIngest, MessageRead, QueuedMessage
from workers.tasks import process_message

router = APIRouter(prefix="/api/messages", tags=["messages"])


def _detail(message: Message) -> dict:
    return {
        "id": message.id,
        "source": message.source,
        "sender_email": message.sender_email,
        "sender_name": message.sender_name,
        "subject": message.subject,
        "raw_content": message.raw_content,
        "received_at": message.received_at,
        "status": message.status,
        "processing_time_ms": message.processing_time_ms,
        "agent_results": message.agent_results,
        "classification": {
            "category": message.classification.category.value,
            "confidence": message.classification.confidence,
            "secondary_category": message.classification.secondary_category,
        }
        if message.classification
        else None,
        "entities": {
            "customer_name": message.entities.customer_name,
            "customer_email": message.entities.customer_email,
            "product_mentioned": message.entities.product_mentioned,
            "order_number": message.entities.order_number,
            "urgency_level": message.entities.urgency_level.value,
            "sentiment": message.entities.sentiment.value,
            "key_topics": message.entities.key_topics,
        }
        if message.entities
        else None,
        "decision": {
            "action_type": message.decision.action_type.value,
            "reasoning": message.decision.reasoning,
            "confidence": message.decision.confidence,
            "rule_triggered": message.decision.rule_triggered,
        }
        if message.decision
        else None,
        "execution": {
            "action_performed": message.execution.action_performed,
            "email_sent": message.execution.email_sent,
            "slack_notified": message.execution.slack_notified,
            "db_updated": message.execution.db_updated,
            "response_draft": message.execution.response_draft,
        }
        if message.execution
        else None,
    }


@router.post("/ingest", response_model=QueuedMessage)
def ingest_message(payload: MessageIngest, db: Session = Depends(get_db)):
    settings = get_settings()
    if settings.n8n_webhook_secret and payload.source == "email" and payload.webhook_secret != settings.n8n_webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    message = Message(
        source=payload.source,
        sender_email=str(payload.sender_email),
        sender_name=payload.sender_name,
        subject=payload.subject,
        raw_content=payload.raw_content,
        status=MessageStatus.PENDING,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    process_message.delay(str(message.id))
    return QueuedMessage(message_id=message.id)


@router.get("", response_model=list[MessageRead])
def list_messages(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    status: MessageStatus | None = None,
    category: MessageCategory | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
):
    stmt = select(Message).order_by(Message.received_at.desc()).offset((page - 1) * limit).limit(limit)
    if status:
        stmt = stmt.where(Message.status == status)
    if category:
        stmt = stmt.join(Classification).where(Classification.category == category)
    if date_from:
        stmt = stmt.where(Message.received_at >= date_from)
    if date_to:
        stmt = stmt.where(Message.received_at <= date_to)
    return db.scalars(stmt).all()


@router.get("/meta/count")
def count_messages(db: Session = Depends(get_db)):
    return {"total": db.scalar(select(func.count(Message.id)))}


@router.get("/{message_id}", response_model=MessageDetail)
def get_message(message_id: UUID, db: Session = Depends(get_db)):
    message = db.scalar(
        select(Message)
        .where(Message.id == message_id)
        .options(
            selectinload(Message.agent_results),
            selectinload(Message.classification),
            selectinload(Message.entities),
            selectinload(Message.decision),
            selectinload(Message.execution),
        )
    )
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return _detail(message)
