from unittest.mock import patch
from lifeos_ai.services.memory_extraction import extract_memories


def test_extracts_user_stated_semantic_memory():
    payload = {"memories": [{"content": "User prefers concise answers", "memoryType": "SEMANTIC",
                            "category": "preference", "confidence": 0.9}]}
    with patch("lifeos_ai.services.memory_extraction.chat_json", return_value=payload):
        result = extract_memories("I prefer concise answers.")
    assert len(result) == 1
    assert result[0]["memory_type"] == "SEMANTIC"


def test_rejects_sensitive_memory():
    payload = {"memories": [{"content": "My password is hunter2", "memoryType": "LONG_TERM",
                            "category": "general", "confidence": 0.9}]}
    with patch("lifeos_ai.services.memory_extraction.chat_json", return_value=payload):
        assert extract_memories("My password is hunter2") == []


def test_extraction_is_fail_soft_when_local_model_is_unavailable():
    with patch("lifeos_ai.services.memory_extraction.chat_json", side_effect=RuntimeError("offline")):
        assert extract_memories("I am working on the LifeOS project.") == []


def test_rejects_sensitive_categories():
    payload = {"memories": [{"content": "A sensitive statement", "memoryType": "SEMANTIC",
                            "category": "health", "confidence": 0.8}]}
    with patch("lifeos_ai.services.memory_extraction.chat_json", return_value=payload):
        assert extract_memories("A message with health information") == []
