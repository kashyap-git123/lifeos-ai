from lifeos_ai.services.memory_extraction import extract_memories


def test_extracts_explicit_preference_as_long_term_semantic_memory():
    result = extract_memories("I prefer concise explanations with practical examples.")
    assert len(result) == 1
    assert result[0]["memory_type"] == "SEMANTIC"
    assert result[0]["memory_scope"] == "LONG_TERM"
    assert "prefer concise" in result[0]["content"]


def test_extracts_explicit_event_as_short_term_episodic_memory():
    result = extract_memories("Today I completed the database migration for LifeOS.")
    assert result[0]["memory_type"] == "EPISODIC"
    assert result[0]["memory_scope"] == "SHORT_TERM"


def test_does_not_extract_unqualified_or_tiny_messages():
    assert extract_memories("Thanks!") == []
    assert extract_memories("The weather is nice today.") == []


def test_extracts_explicit_remember_request():
    result = extract_memories("Please remember that I use Java 21 for this project.")
    assert result[0]["confidence"] == 0.95
