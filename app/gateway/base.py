from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from app.core.config import ProviderConfig
from app.gateway.schemas import GenerationRequest, GenerationResponse


class BaseProvider(ABC):
    def __init__(self, name: str, config: ProviderConfig):
        self.name = name
        self.config = config

    @abstractmethod
    async def generate(self, request: GenerationRequest) -> GenerationResponse:
        """Non-streaming completion."""

    @abstractmethod
    async def stream(self, request: GenerationRequest) -> AsyncIterator[str]:
        """Streaming completion, yields text chunks."""