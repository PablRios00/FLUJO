from sqlalchemy import select
from sqlalchemy.orm import Session

from memory.embeddings import generate_embedding
from models.database import CustomerHistory


def _serialize(rows: list[CustomerHistory]) -> list[dict]:
    return [
        {
            "summary": row.interaction_summary,
            "outcome": row.outcome,
            "interaction_date": row.interaction_date.isoformat(),
        }
        for row in rows
    ]


def search_customer_history(db: Session, customer_email: str, message: str, limit: int = 5) -> list[dict]:
    embedding = generate_embedding(message)
    if not embedding:
        rows = db.scalars(
            select(CustomerHistory)
            .where(CustomerHistory.customer_email == customer_email)
            .order_by(CustomerHistory.interaction_date.desc())
            .limit(limit)
        ).all()
        return _serialize(list(rows))

    stmt = (
        select(CustomerHistory)
        .where(CustomerHistory.customer_email == customer_email, CustomerHistory.embedding.is_not(None))
        .order_by(CustomerHistory.embedding.cosine_distance(embedding))
        .limit(limit)
    )
    try:
        rows = db.scalars(stmt).all()
    except Exception:
        rows = db.scalars(
            select(CustomerHistory)
            .where(CustomerHistory.customer_email == customer_email)
            .order_by(CustomerHistory.interaction_date.desc())
            .limit(limit)
        ).all()
    return _serialize(list(rows))


def save_customer_interaction(db: Session, customer_email: str, summary: str, outcome: str) -> None:
    db.add(
        CustomerHistory(
            customer_email=customer_email,
            interaction_summary=summary,
            embedding=generate_embedding(summary),
            outcome=outcome,
        )
    )
