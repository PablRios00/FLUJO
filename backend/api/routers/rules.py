from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.database import BusinessRule, get_db
from models.schemas import BusinessRuleCreate, BusinessRuleUpdate

router = APIRouter(prefix="/api/rules", tags=["rules"])


def _serialize(rule: BusinessRule) -> dict:
    return {
        "id": str(rule.id),
        "name": rule.name,
        "description": rule.description,
        "condition_category": rule.condition_category,
        "condition_sentiment": rule.condition_sentiment,
        "condition_urgency": rule.condition_urgency,
        "condition_keywords": rule.condition_keywords,
        "action_type": rule.action_type.value,
        "priority": rule.priority,
        "is_active": rule.is_active,
        "created_at": rule.created_at.isoformat(),
    }


@router.get("")
def list_rules(db: Session = Depends(get_db)):
    return [_serialize(rule) for rule in db.scalars(select(BusinessRule).order_by(BusinessRule.priority.asc())).all()]


@router.post("")
def create_rule(payload: BusinessRuleCreate, db: Session = Depends(get_db)):
    rule = BusinessRule(**payload.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return _serialize(rule)


@router.put("/{rule_id}")
def update_rule(rule_id: UUID, payload: BusinessRuleUpdate, db: Session = Depends(get_db)):
    rule = db.get(BusinessRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    for key, value in payload.model_dump().items():
        setattr(rule, key, value)
    db.commit()
    db.refresh(rule)
    return _serialize(rule)


@router.delete("/{rule_id}")
def delete_rule(rule_id: UUID, db: Session = Depends(get_db)):
    rule = db.get(BusinessRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    db.delete(rule)
    db.commit()
    return {"deleted": True}
