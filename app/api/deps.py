from functools import lru_cache
from app.gateway.router import Gateway
from app.guardrails.pipeline import GuardedGateway


@lru_cache
def get_gateway() -> Gateway:
    return Gateway(priority=["groq", "ollama"])


@lru_cache
def get_guarded_gateway() -> GuardedGateway:
    return GuardedGateway(get_gateway())