import json
import re
from typing import TypeVar
from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


def _extract_json_block(text: str) -> str:
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fenced:
        return fenced.group(1)
    brace = re.search(r"\{.*\}", text, re.DOTALL)
    return brace.group(0) if brace else text


def parse_structured(text: str, schema: type[T]) -> tuple[T | None, str | None]:
    candidate = _extract_json_block(text)
    try:
        data = json.loads(candidate)
        return schema.model_validate(data), None
    except (json.JSONDecodeError, ValidationError) as exc:
        return None, str(exc)