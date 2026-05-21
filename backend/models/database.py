import enum
import uuid
from datetime import datetime, timezone

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text, create_engine, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from config.settings import get_settings


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class MessageStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    AWAITING_HUMAN = "AWAITING_HUMAN"


class MessageCategory(str, enum.Enum):
    TECHNICAL_SUPPORT = "TECHNICAL_SUPPORT"
    COMMERCIAL_INQUIRY = "COMMERCIAL_INQUIRY"
    COMPLAINT = "COMPLAINT"
    SPAM = "SPAM"
    URGENT = "URGENT"
    OTHER = "OTHER"


class UrgencyLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Sentiment(str, enum.Enum):
    POSITIVE = "POSITIVE"
    NEUTRAL = "NEUTRAL"
    NEGATIVE = "NEGATIVE"
    VERY_NEGATIVE = "VERY_NEGATIVE"


class ActionType(str, enum.Enum):
    AUTO_REPLY = "AUTO_REPLY"
    ESCALATE_HUMAN = "ESCALATE_HUMAN"
    CREATE_TICKET = "CREATE_TICKET"
    UPDATE_CRM = "UPDATE_CRM"
    IGNORE = "IGNORE"


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[str] = mapped_column(String(40), default="webhook")
    sender_email: Mapped[str] = mapped_column(String(255), index=True)
    sender_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subject: Mapped[str | None] = mapped_column(String(500), nullable=True)
    raw_content: Mapped[str] = mapped_column(Text)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    status: Mapped[MessageStatus] = mapped_column(Enum(MessageStatus), default=MessageStatus.PENDING, index=True)
    processing_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    agent_results: Mapped[list["AgentResult"]] = relationship(cascade="all, delete-orphan", back_populates="message")
    classification: Mapped["Classification | None"] = relationship(cascade="all, delete-orphan", back_populates="message", uselist=False)
    entities: Mapped["ExtractedEntities | None"] = relationship(cascade="all, delete-orphan", back_populates="message", uselist=False)
    decision: Mapped["Decision | None"] = relationship(cascade="all, delete-orphan", back_populates="message", uselist=False)
    execution: Mapped["Execution | None"] = relationship(cascade="all, delete-orphan", back_populates="message", uselist=False)


class AgentResult(Base):
    __tablename__ = "agent_results"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), index=True)
    agent_name: Mapped[str] = mapped_column(String(40))
    input_data: Mapped[dict] = mapped_column(JSONB, default=dict)
    output_data: Mapped[dict] = mapped_column(JSONB, default=dict)
    reasoning: Mapped[str] = mapped_column(Text, default="")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    message: Mapped[Message] = relationship(back_populates="agent_results")


class Classification(Base):
    __tablename__ = "classifications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), unique=True, index=True)
    category: Mapped[MessageCategory] = mapped_column(Enum(MessageCategory))
    confidence: Mapped[float] = mapped_column(Float)
    secondary_category: Mapped[str | None] = mapped_column(String(120), nullable=True)

    message: Mapped[Message] = relationship(back_populates="classification")


class ExtractedEntities(Base):
    __tablename__ = "extracted_entities"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), unique=True, index=True)
    customer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    customer_email: Mapped[str] = mapped_column(String(255))
    product_mentioned: Mapped[str | None] = mapped_column(String(255), nullable=True)
    order_number: Mapped[str | None] = mapped_column(String(120), nullable=True)
    urgency_level: Mapped[UrgencyLevel] = mapped_column(Enum(UrgencyLevel), default=UrgencyLevel.LOW)
    sentiment: Mapped[Sentiment] = mapped_column(Enum(Sentiment), default=Sentiment.NEUTRAL)
    key_topics: Mapped[list[str]] = mapped_column(JSONB, default=list)

    message: Mapped[Message] = relationship(back_populates="entities")


class Decision(Base):
    __tablename__ = "decisions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), unique=True, index=True)
    action_type: Mapped[ActionType] = mapped_column(Enum(ActionType))
    reasoning: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)
    rule_triggered: Mapped[str | None] = mapped_column(String(255), nullable=True)

    message: Mapped[Message] = relationship(back_populates="decision")


class Execution(Base):
    __tablename__ = "executions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), unique=True, index=True)
    action_performed: Mapped[str] = mapped_column(String(255))
    email_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    slack_notified: Mapped[bool] = mapped_column(Boolean, default=False)
    db_updated: Mapped[bool] = mapped_column(Boolean, default=False)
    response_draft: Mapped[str | None] = mapped_column(Text, nullable=True)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    message: Mapped[Message] = relationship(back_populates="execution")


class CustomerHistory(Base):
    __tablename__ = "customer_history"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_email: Mapped[str] = mapped_column(String(255), index=True)
    interaction_summary: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
    interaction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    outcome: Mapped[str] = mapped_column(String(255), default="processed")


class BusinessRule(Base):
    __tablename__ = "business_rules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    condition_category: Mapped[str | None] = mapped_column(String(80), nullable=True)
    condition_sentiment: Mapped[str | None] = mapped_column(String(80), nullable=True)
    condition_urgency: Mapped[str | None] = mapped_column(String(80), nullable=True)
    condition_keywords: Mapped[list[str]] = mapped_column(JSONB, default=list)
    action_type: Mapped[ActionType] = mapped_column(Enum(ActionType))
    priority: Mapped[int] = mapped_column(Integer, default=100)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class HumanFeedback(Base):
    __tablename__ = "human_feedback"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), index=True)
    original_category: Mapped[str] = mapped_column(String(80))
    corrected_category: Mapped[str] = mapped_column(String(80))
    feedback_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[str] = mapped_column(String(255), default="human_reviewer")
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


settings = get_settings()
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def init_db() -> None:
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
