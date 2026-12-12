"""Speech-to-text adapter using faster-whisper with lazy model loading."""
from __future__ import annotations
import os, tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

@lru_cache(maxsize=2)
def _load_whisper(model_size: str, device: str, compute_type: str) -> Any:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Speech-to-text requires optional dependencies: pip install -e '.[multimodal]'.") from exc
    return WhisperModel(model_size, device=device, compute_type=compute_type)

def transcribe_audio(audio: bytes, filename: str = "recording.wav", *, model_size: str = "tiny", device: str = "cpu", compute_type: str = "int8") -> dict[str, Any]:
    if not audio: raise ValueError("Audio upload is empty.")
    suffix = Path(filename).suffix.lower()
    if suffix not in {".wav", ".mp3", ".m4a", ".mp4", ".webm", ".ogg", ".flac", ".mpeg"}: raise ValueError("Unsupported audio extension.")
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp:
            temp.write(audio); temp_path = temp.name
        model = _load_whisper(model_size, device, compute_type)
        segments, info = model.transcribe(temp_path, vad_filter=True)
        items = [{"start": round(float(s.start), 3), "end": round(float(s.end), 3), "text": s.text.strip()} for s in segments]
        return {"text": " ".join(s["text"] for s in items).strip(), "language": info.language, "languageProbability": round(float(info.language_probability), 4), "segments": items, "model": f"faster-whisper:{model_size}"}
    finally:
        if temp_path and os.path.exists(temp_path): os.remove(temp_path)
