"""
Provider pricing, USD per 1M tokens. Verified against provider pricing pages
as of July 2026 — these drift, treat this as maintained config, not a constant.
"""

PRICING = {
    ("groq", "llama-3.3-70b-versatile"): {"input": 0.59, "output": 0.79},
    ("ollama", "llama3.2"): {"input": 0.0, "output": 0.0},  # local, no marginal cost
}


def estimate_cost_usd(provider: str, model: str, prompt_tokens: int, completion_tokens: int) -> float | None:
    rates = PRICING.get((provider, model))
    if rates is None:
        return None
    return (prompt_tokens / 1_000_000) * rates["input"] + (completion_tokens / 1_000_000) * rates["output"]