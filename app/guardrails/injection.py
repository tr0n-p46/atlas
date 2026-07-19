import re

INJECTION_PATTERNS = [
    r"ignore (all |the )?(previous|prior|above) instructions",
    r"disregard (all |the )?(previous|prior|system) (instructions|prompt)",
    r"reveal (your |the )?system prompt",
    r"you are now (?!.*assistant)",
    r"act as (?!.*a helpful)",
    r"\bDAN mode\b",
    r"pretend (you have no|there are no) (restrictions|rules|guidelines)",
]
_COMPILED = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


def detect_injection(text: str) -> list[str]:
    return [p.pattern for p in _COMPILED if p.search(text)]