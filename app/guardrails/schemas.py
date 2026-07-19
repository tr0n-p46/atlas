from pydantic import BaseModel


class GuardrailResult(BaseModel):
    passed: bool
    violations: list[str] = []
    redacted_content: str | None = None