from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.database import ActionType, Classification, Decision, ExtractedEntities, Message, MessageStatus, get_db

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week = now - timedelta(days=7)
    month = now - timedelta(days=30)

    total_today = db.scalar(select(func.count(Message.id)).where(Message.received_at >= today)) or 0
    total_week = db.scalar(select(func.count(Message.id)).where(Message.received_at >= week)) or 0
    total_month = db.scalar(select(func.count(Message.id)).where(Message.received_at >= month)) or 0
    completed = db.scalar(select(func.count(Message.id)).where(Message.status == MessageStatus.COMPLETED)) or 0
    total_processed = db.scalar(select(func.count(Message.id)).where(Message.status.in_([MessageStatus.COMPLETED, MessageStatus.AWAITING_HUMAN]))) or 0
    human = db.scalar(select(func.count(Message.id)).where(Message.status == MessageStatus.AWAITING_HUMAN)) or 0
    pending = db.scalar(select(func.count(Message.id)).where(Message.status.in_([MessageStatus.PENDING, MessageStatus.PROCESSING]))) or 0
    avg_ms = db.scalar(select(func.avg(Message.processing_time_ms)).where(Message.processing_time_ms.is_not(None))) or 0
    automated = db.scalar(select(func.count(Decision.id)).where(Decision.action_type != ActionType.ESCALATE_HUMAN)) or 0

    distribution = db.execute(select(Classification.category, func.count(Classification.id)).group_by(Classification.category)).all()
    hourly = db.execute(
        select(func.date_trunc("hour", Message.received_at).label("hour"), func.count(Message.id))
        .where(Message.received_at >= now - timedelta(hours=24))
        .group_by("hour")
        .order_by("hour")
    ).all()
    topic_counts: dict[str, int] = {}
    for topics in db.scalars(select(ExtractedEntities.key_topics)).all():
        for topic in topics or []:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
    top_keywords = sorted(topic_counts.items(), key=lambda item: item[1], reverse=True)[:5]

    return {
        "total_today": total_today,
        "total_week": total_week,
        "total_month": total_month,
        "automation_rate": round((automated / total_processed) * 100, 1) if total_processed else 0,
        "completed": completed,
        "pending_queue": pending,
        "awaiting_human": human,
        "average_processing_ms": int(avg_ms or 0),
        "category_distribution": [{"category": category.value, "count": count} for category, count in distribution],
        "hourly_volume": [{"hour": hour.isoformat(), "count": count} for hour, count in hourly],
        "top_keywords": [{"topic": topic, "count": count} for topic, count in top_keywords],
    }


@router.get("/recent")
def recent_messages(db: Session = Depends(get_db)):
    rows = db.scalars(select(Message).order_by(Message.received_at.desc()).limit(10)).all()
    return [
        {
            "id": str(message.id),
            "received_at": message.received_at.isoformat(),
            "sender_email": message.sender_email,
            "sender_name": message.sender_name,
            "subject": message.subject,
            "status": message.status.value,
            "processing_time_ms": message.processing_time_ms,
            "category": message.classification.category.value if message.classification else None,
            "urgency": message.entities.urgency_level.value if message.entities else None,
            "action": message.decision.action_type.value if message.decision else None,
        }
        for message in rows
    ]
