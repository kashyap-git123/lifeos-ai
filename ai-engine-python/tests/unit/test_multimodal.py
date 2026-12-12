from __future__ import annotations
import pytest
from fastapi.testclient import TestClient
from lifeos_ai.main import create_app
from lifeos_ai.core.config import get_settings
from lifeos_ai.services.multimodal.meetings import summarize_transcript
from lifeos_ai.services.multimodal.ocr import extract_text_from_image

def test_meeting_summary_extracts_decisions_and_actions():
    result=summarize_transcript("The team agreed to ship on Friday. Maya will test the release build.", "Release review")
    assert result["title"]=="Release review" and result["decisionsCandidates"]
    assert any("Maya will test" in item for item in result["actionItemsCandidates"])
    assert result["requiresHumanReview"] is True

def test_meeting_summary_rejects_empty_transcript():
    with pytest.raises(ValueError): summarize_transcript("  ")

def test_ocr_rejects_unsupported_extension():
    with pytest.raises(ValueError): extract_text_from_image(b"not-image", "payload.exe")

def test_multimodal_routes_require_internal_token(monkeypatch):
    monkeypatch.setenv("LIFEOS_INTERNAL_API_TOKEN","test-token"); monkeypatch.setenv("LIFEOS_ENVIRONMENT","test"); get_settings.cache_clear()
    try:
        client=TestClient(create_app())
        assert client.get("/internal/v1/multimodal/capabilities").status_code==401
        response=client.get("/internal/v1/multimodal/capabilities",headers={"X-Internal-Service-Token":"test-token"})
        assert response.status_code==200 and "speechToText" in response.json()
    finally: get_settings.cache_clear()
