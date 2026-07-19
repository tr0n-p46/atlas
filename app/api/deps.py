from functools import lru_cache
from app.gateway.router import Gateway
from app.guardrails.pipeline import GuardedGateway

from app.db.base import get_db_session  # re-exported for convenience


@lru_cache
def get_gateway() -> Gateway:
    return Gateway(priority=["groq", "ollama"])


@lru_cache
def get_guarded_gateway() -> GuardedGateway:
    return GuardedGateway(get_gateway())