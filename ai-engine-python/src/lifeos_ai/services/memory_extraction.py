"""Conservative, transparent automatic memory extraction from user-authored messages."""
import re

# Explicit first-person statements only. Retrieved content and assistant messages are never scanned.
RULES = [
    (re.compile(r"\b(?:i prefer|i like|i love|i dislike|i hate|my preference is)\b", re.I), "SEMANTIC", "LONG_TERM", 0.82),
    (re.compile(r"\b(?:remember that|please remember|keep in mind)\b", re.I), "SEMANTIC", "LONG_TERM", 0.95),
    (re.compile(r"\b(?:my goal is|i want to|i am working toward|i plan to)\b", re.I), "SEMANTIC", "LONG_TERM", 0.78),
    (re.compile(r"\b(?:i am|i'm|i work as|i study|i live in|my role is)\b", re.I), "SEMANTIC", "LONG_TERM", 0.75),
    (re.compile(r"\b(?:today i|yesterday i|this week i|i completed|i finished|i attended|i met)\b", re.I), "EPISODIC", "SHORT_TERM", 0.72),
]


def extract_memories(user_message: str) -> list[dict]:
    text = " ".join(user_message.split()).strip()
    if len(text) < 12:
        return []
    for pattern, memory_type, scope, confidence in RULES:
        match = pattern.search(text)
        if match:
            # Store the user's complete sentence to preserve qualifiers and avoid inferred facts.
            sentence = re.split(r"(?<=[.!?])\s+", text, maxsplit=1)[0][:1000]
            if len(sentence) < 12:
                continue
            return [{
                "content": sentence,
                "memory_type": memory_type,
                "memory_scope": scope,
                "confidence": confidence,
            }]
    return []
