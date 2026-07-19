from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import GatewayLog
from app.gateway.schemas import GenerationResponse
from app.guardrails.schemas import GuardrailResult
from app.gateway.pricing import estimate_cost_usd


async def log_generation(
    session: AsyncSession,
    response: GenerationResponse,
    input_check: GuardrailResult,
    output_check: GuardrailResult,
) -> None:
    log = GatewayLog(
        provider=response.provider,
        model=response.model,
        prompt_tokens=response.usage.prompt_tokens,
        completion_tokens=response.usage.completion_tokens,
        total_tokens=response.usage.total_tokens,
        latency_ms=response.latency_ms,
        finish_reason=response.finish_reason,
        input_guardrail_passed=input_check.passed,
        output_guardrail_passed=output_check.passed,
        guardrail_violations=(input_check.violations + output_check.violations) or None,
        estimated_cost_usd=estimate_cost_usd(
            response.provider, response.model,
            response.usage.prompt_tokens, response.usage.completion_tokens,
        ),
    )
    session.add(log)
    await session.commit()