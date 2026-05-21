from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.database import HumanFeedback, Message, MessageStatus, get_db
from models.schemas import FeedbackCreate

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("/{message_id}")
def create_feedback(message_id: UUID, payload: FeedbackCreate, db: Session = Depends(get_db)):
    message = db.get(Message, message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    original = message.classification.category.value if message.classification else "UNKNOWN"
    feedback = HumanFeedback(
        message_id=message.id,
        original_category=original,
        corrected_category=payload.corrected_category.value,
        feedback_note=payload.feedback_note,
        reviewed_by=payload.reviewed_by,
    )
    message.status = MessageStatus.COMPLETED
    db.add(feedback)
    db.commit()
    return {"saved": True, "original_category": original, "corrected_category": payload.corrected_category.value}
