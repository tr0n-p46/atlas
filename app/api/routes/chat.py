from fastapi import APIRouter, Depends

from app.gateway.schemas import GenerationRequest
from app.guardrails.pipeline import GuardedGateway
from app.api.deps import get_guarded_gateway
from app.api.schemas import ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, summary="Guardrail-checked chat completion")
async def chat(
    request: GenerationRequest,
    guarded: GuardedGateway = Depends(get_guarded_gateway),
) -> ChatResponse:
    response, input_check, output_check = await guarded.generate(request)
    return ChatResponse(response=response, input_guardrail=input_check, output_guardrail=output_check)