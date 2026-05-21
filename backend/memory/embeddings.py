import hashlib
import random

from openai import OpenAI

from config.settings import get_settings


def _deterministic_embedding(text: str, dimensions: int = 1536) -> list[float]:
    seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)
    rng = random.Random(seed)
    return [rng.uniform(-0.02, 0.02) for _ in range(dimensions)]


def generate_embedding(text: str) -> list[float]:
    settings = get_settings()
    if not settings.openai_api_key:
        return _deterministic_embedding(text)
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.embeddings.create(model=settings.openai_embedding_model, input=text[:8000])
        return response.data[0].embedding
    except Exception:
        return _deterministic_embedding(text)
