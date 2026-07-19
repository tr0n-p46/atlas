import time
from openai import AsyncOpenAI

from app.gateway.base import BaseProvider
from app.gateway.schemas import GenerationRequest, GenerationResponse, Usage


class OpenAICompatibleProvider(BaseProvider):
    def __init__(self, name, config):
        super().__init__(name, config)
        self._client = AsyncOpenAI(api_key=config.api_key, base_url=config.base_url)

    async def generate(self, request: GenerationRequest) -> GenerationResponse:
        model = request.model or self.config.default_model
        start = time.perf_counter()

        response = await self._client.chat.completions.create(
            model=model,
            messages=[m.model_dump() for m in request.messages],
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
        latency_ms = (time.perf_counter() - start) * 1000
        choice = response.choices[0]
        u = response.usage  # some local/OSS backends omit this — guard it

        return GenerationResponse(
            content=choice.message.content or "",
            provider=self.name,
            model=model,
            usage=Usage(
                prompt_tokens=getattr(u, "prompt_tokens", 0) or 0,
                completion_tokens=getattr(u, "completion_tokens", 0) or 0,
                total_tokens=getattr(u, "total_tokens", 0) or 0,
            ),
            latency_ms=latency_ms,
            finish_reason=choice.finish_reason,
        )

    async def stream(self, request: GenerationRequest):
        model = request.model or self.config.default_model
        stream = await self._client.chat.completions.create(
            model=model,
            messages=[m.model_dump() for m in request.messages],
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta