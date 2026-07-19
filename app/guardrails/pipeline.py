from app.gateway.router import Gateway
from app.gateway.schemas import GenerationRequest, GenerationResponse
from app.guardrails.schemas import GuardrailResult
from app.guardrails.pii import detect_pii, redact_pii
from app.guardrails.injection import detect_injection


class GuardedGateway:
    def __init__(self, gateway: Gateway):
        self._gateway = gateway

    def check_input(self, request: GenerationRequest) -> GuardrailResult:
        user_text = " ".join(m.content for m in request.messages if m.role == "user")
        violations = detect_injection(user_text)
        return GuardrailResult(passed=not violations, violations=violations)

    async def generate(self, request: GenerationRequest) -> tuple[GenerationResponse, GuardrailResult, GuardrailResult]:
        input_result = self.check_input(request)
        response = await self._gateway.generate(request)

        pii_found = detect_pii(response.content)
        output_result = GuardrailResult(
            passed=not pii_found,
            violations=pii_found,
            redacted_content=redact_pii(response.content) if pii_found else None,
        )
        return response, input_result, output_result