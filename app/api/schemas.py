from pydantic import BaseModel
from app.gateway.schemas import GenerationResponse
from app.guardrails.schemas import GuardrailResult


class ChatResponse(BaseModel):
    response: GenerationResponse
    input_guardrail: GuardrailResult
    output_guardrail: GuardrailResult