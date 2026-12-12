"""Authenticated internal endpoints for Phase 13 multimodal features."""
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.services.multimodal.meetings import summarize_transcript
from lifeos_ai.services.multimodal.ocr import extract_text_from_image
from lifeos_ai.services.multimodal.speech import transcribe_audio
from lifeos_ai.services.multimodal.vision import answer_image_question
router = APIRouter(prefix="/internal/v1/multimodal", tags=["multimodal-ai"], dependencies=[Depends(require_internal_service_token)])
MAX_AUDIO_BYTES = 100 * 1024 * 1024
MAX_IMAGE_BYTES = 20 * 1024 * 1024
class MeetingSummaryRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=200_000)
    title: str = Field(default="Meeting summary", max_length=200)
    language: str | None = Field(default=None, max_length=20)
async def _read_limited(file: UploadFile, limit: int) -> bytes:
    data = await file.read(limit + 1)
    if not data: raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > limit: raise HTTPException(status_code=413, detail="Uploaded file exceeds the allowed size.")
    return data
@router.get("/capabilities")
def capabilities() -> dict:
    return {"speechToText": {"provider": "faster-whisper", "defaultModel": "tiny", "requiresOptionalInstall": True}, "ocr": {"provider": "Tesseract", "languages": ["eng"], "requiresSystemBinary": True}, "imageUnderstanding": {"provider": "BLIP VQA", "model": "Salesforce/blip-vqa-base", "requiresOptionalInstall": True}, "meetingSummary": {"provider": "extractive-rules", "humanReviewRequired": True}}
@router.post("/speech-to-text")
async def speech_to_text(file: UploadFile = File(...)) -> dict:
    data = await _read_limited(file, MAX_AUDIO_BYTES)
    try: return transcribe_audio(data, file.filename or "recording.wav")
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
@router.post("/ocr")
async def ocr(file: UploadFile = File(...), language: str = Form("eng")) -> dict:
    data = await _read_limited(file, MAX_IMAGE_BYTES)
    try: return extract_text_from_image(data, file.filename or "image.png", language)
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
@router.post("/image-understanding")
async def image_understanding(file: UploadFile = File(...), question: str = Form("Describe this image.")) -> dict:
    data = await _read_limited(file, MAX_IMAGE_BYTES)
    try: return answer_image_question(data, question)
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
@router.post("/meeting-summary")
def meeting_summary(request: MeetingSummaryRequest) -> dict:
    try: return summarize_transcript(request.transcript, request.title, request.language)
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc
@router.post("/meeting-from-audio")
async def meeting_from_audio(file: UploadFile = File(...), title: str = Form("Meeting summary")) -> dict:
    data = await _read_limited(file, MAX_AUDIO_BYTES)
    try:
        transcript = transcribe_audio(data, file.filename or "meeting.wav")
        result = summarize_transcript(transcript["text"], title, transcript.get("language"))
        result["transcription"] = {k: v for k, v in transcript.items() if k != "text"}
        return result
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
