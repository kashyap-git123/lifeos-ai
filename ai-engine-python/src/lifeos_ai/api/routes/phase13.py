"""Protected endpoints for local multimodal AI capabilities."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.services.phase13_multimodal import (
    run_ocr,
    summarize_meeting,
    transcribe_audio,
    understand_image,
)

router = APIRouter(
    prefix="/internal/v1/multimodal",
    tags=["multimodal"],
    dependencies=[Depends(require_internal_service_token)],
)


class AudioPayload(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    contentType: str
    contentBase64: str = Field(min_length=8, max_length=35_000_000)
    language: str | None = None


class ImagePayload(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    contentType: str
    contentBase64: str = Field(min_length=8, max_length=14_000_000)


class VisionPayload(ImagePayload):
    question: str = Field(default="Describe this image.", min_length=3, max_length=2000)


class MeetingPayload(AudioPayload):
    title: str = Field(default="Meeting", min_length=1, max_length=200)


@router.post("/speech-to-text")
def speech_to_text(payload: AudioPayload):
    return transcribe_audio(
        payload.filename, payload.contentType, payload.contentBase64, payload.language
    )


@router.post("/ocr")
def ocr(payload: ImagePayload):
    return run_ocr(payload.filename, payload.contentType, payload.contentBase64)


@router.post("/image-understanding")
def image_understanding(payload: VisionPayload):
    return understand_image(
        payload.filename, payload.contentType, payload.contentBase64, payload.question
    )


@router.post("/meeting-summary")
def meeting_summary(payload: MeetingPayload):
    transcript = transcribe_audio(
        payload.filename, payload.contentType, payload.contentBase64, payload.language
    )
    return {
        "transcription": transcript,
        "meetingNotes": summarize_meeting(payload.title, transcript["transcript"]),
    }
