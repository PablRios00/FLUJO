from uuid import UUID

from celery import Celery

from agents.graph import run_message_graph
from config.settings import get_settings
from models.database import Message, SessionLocal

settings = get_settings()
celery_app = Celery("flujo", broker=settings.redis_url, backend=settings.celery_result_backend)
celery_app.conf.update(task_track_started=True, worker_prefetch_multiplier=1)


@celery_app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def process_message(self, message_id: str) -> dict:
    with SessionLocal() as db:
        message = db.get(Message, UUID(message_id))
        if not message:
            raise ValueError(f"Message {message_id} not found")
        db.expunge(message)
    return run_message_graph(message)
