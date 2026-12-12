"""Deterministic meeting-note extraction; outputs are suggestions for human review."""
import re
_DECISION_TERMS = ("decided", "decision", "agreed", "approved", "finalized", "finalised")
_ACTION_TERMS = (" will ", "action:", "todo", "to-do", "follow up", "assigned to", "owner:")
def summarize_transcript(transcript: str, title: str = "Meeting summary", language: str | None = None) -> dict:
    normalized = re.sub(r"\\s+", " ", transcript).strip()
    if not normalized: raise ValueError("Transcript must not be empty.")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\\s+", normalized) if s.strip()]
    ranked = sorted(enumerate(sentences), key=lambda item: (-len(item[1]), item[0]))[:3]
    summary = " ".join(s for _, s in sorted(ranked))
    decisions = [s for s in sentences if any(term in f" {s.lower()} " for term in _DECISION_TERMS)]
    actions = [s for s in sentences if any(term in f" {s.lower()} " for term in _ACTION_TERMS)]
    return {"title": title.strip() or "Meeting summary", "summary": summary, "decisionsCandidates": decisions, "actionItemsCandidates": actions, "transcript": transcript, "language": language, "method": "extractive-rule-based", "requiresHumanReview": True, "note": "Decisions and action items are heuristic candidates; confirm owners and due dates before creating tasks."}
