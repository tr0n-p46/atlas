import asyncio
import logging

from app.core.config import settings
from app.core.exceptions import AllProvidersFailedError
from app.gateway.base import BaseProvider
from app.gateway.openai_compatible import OpenAICompatibleProvider
from app.gateway.circuit_breaker import CircuitBreaker
from app.gateway.schemas import GenerationRequest, GenerationResponse

from openai import APIStatusError, APIConnectionError, APITimeoutError

logger = logging.getLogger("atlas.gateway")

RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, APIStatusError):
        return exc.status_code in RETRYABLE_STATUS_CODES
    if isinstance(exc, (APIConnectionError, APITimeoutError, asyncio.TimeoutError)):
        return True
    return False  # unknown error shape — don't assume it's safe to retry


class Gateway:
    def __init__(self, priority: list[str] | None = None):
        self._providers: dict[str, BaseProvider] = self._build_providers()
        self._breakers = {name: CircuitBreaker() for name in self._providers}
        self.priority = priority or list(self._providers.keys())

    def _build_providers(self) -> dict[str, BaseProvider]:
        providers = {}
        for name, cfg in settings.providers.items():
            if cfg.type == "openai_compatible":
                providers[name] = OpenAICompatibleProvider(name, cfg)
            # elif cfg.type == "anthropic": ...  (next module)
        return providers


    async def generate(
        self, request: GenerationRequest, max_retries: int = 2, timeout_s: float = 20.0
    ) -> GenerationResponse:
        last_error: Exception | None = None

        for provider_name in self.priority:
            breaker = self._breakers[provider_name]
            if not breaker.allow_request():
                logger.warning(f"skipping {provider_name}: circuit open")
                continue

            provider = self._providers[provider_name]
            for attempt in range(max_retries + 1):
                try:
                    response = await asyncio.wait_for(provider.generate(request), timeout=timeout_s)
                    breaker.record_success()
                    return response
                except Exception as exc:
                    last_error = exc
                    breaker.record_failure()
                    logger.warning(f"{provider_name} attempt {attempt} failed: {exc}")
                    if not _is_retryable(exc):
                        logger.info(f"{provider_name}: non-retryable, skipping remaining retries")
                        break
                    if attempt < max_retries:
                        await asyncio.sleep((2 ** attempt) * 0.5)

        raise AllProvidersFailedError(f"All providers exhausted. Last error: {last_error}")