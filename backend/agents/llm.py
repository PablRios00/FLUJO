import json
from typing import TypeVar

from openai import OpenAI
from pydantic import BaseModel

from config.settings import get_settings

T = TypeVar("T", bound=BaseModel)


def get_client() -> OpenAI | None:
    settings = get_settings()
    if not settings.openai_api_key:
        return None
    return OpenAI(api_key=settings.openai_api_key)


def structured_completion(system: str, user: str, schema: type[T]) -> T | None:
    client = get_client()
    if client is None:
        return None
    settings = get_settings()
    try:
        completion = client.beta.chat.completions.parse(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format=schema,
            temperature=0.1,
        )
        return completion.choices[0].message.parsed
    except Exception:
        try:
            completion = client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": system + "\nDevuelve solo JSON válido."},
                    {"role": "user", "content": user},
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
            )
            return schema.model_validate(json.loads(completion.choices[0].message.content or "{}"))
        except Exception:
            return None
