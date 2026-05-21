from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from models.database import ActionType, MessageCategory, MessageStatus, Sentiment, UrgencyLevel


class MessageIngest(BaseModel):
    source: str = "webhook"
    sender_email: EmailStr
    sender_name: str | None = None
    subject: str | None = None
    raw_content: str = Field(min_length=1)
    webhook_secret: str | None = None


class QueuedMessage(BaseModel):
    message_id: UUID
    status: str = "queued"


class ClassificationOut(BaseModel):
    category: MessageCategory
    secondary_category: str | None = None
    confidence: float = Field(ge=0, le=1)
    reasoning: str


class EntitiesOut(BaseModel):
    customer_name: str | None = None
    customer_email: str
    product_mentioned: str | None = None
    order_number: str | None = None
    urgency_level: UrgencyLevel
    sentiment: Sentiment
    key_topics: list[str] = Field(default_factory=list)


class DecisionOut(BaseModel):
    action_type: ActionType
    reasoning: str
    confidence: float = Field(ge=0, le=1)
    rule_triggered: str | None = None
    suggested_tone: str = "professional"


class ExecutionOut(BaseModel):
    action_performed: str
    email_sent: bool = False
    slack_notified: bool = False
    db_updated: bool = False
    response_draft: str | None = None


class AgentResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_name: str
    input_data: dict
    output_data: dict
    reasoning: str
    confidence: float
    duration_ms: int
    created_at: datetime


class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source: str
    sender_email: str
    sender_name: str | None
    subject: str | None
    raw_content: str
    received_at: datetime
    status: MessageStatus
    processing_time_ms: int | None


class MessageDetail(MessageRead):
    agent_results: list[AgentResultRead] = Field(default_factory=list)
    classification: dict | None = None
    entities: dict | None = None
    decision: dict | None = None
    execution: dict | None = None


class BusinessRuleCreate(BaseModel):
    name: str
    description: str = ""
    condition_category: str | None = None
    condition_sentiment: str | None = None
    condition_urgency: str | None = None
    condition_keywords: list[str] = Field(default_factory=list)
    action_type: ActionType
    priority: int = 100
    is_active: bool = True


class BusinessRuleUpdate(BusinessRuleCreate):
    pass


class FeedbackCreate(BaseModel):
    corrected_category: MessageCategory
    feedback_note: str | None = None
    reviewed_by: str = "human_reviewer"
