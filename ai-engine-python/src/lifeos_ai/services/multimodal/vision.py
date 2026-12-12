"""Optional BLIP visual question-answering adapter."""
from functools import lru_cache
from io import BytesIO
from typing import Any
@lru_cache(maxsize=1)
def _load_blip() -> tuple[Any, Any]:
    try: from transformers import BlipForQuestionAnswering, BlipProcessor
    except ImportError as exc: raise RuntimeError("Image understanding requires Transformers. Install with: pip install -e '.[multimodal]'.") from exc
    model_id = "Salesforce/blip-vqa-base"
    return BlipProcessor.from_pretrained(model_id), BlipForQuestionAnswering.from_pretrained(model_id)
def answer_image_question(data: bytes, question: str) -> dict[str, str]:
    if not data: raise ValueError("Image upload is empty.")
    if not question.strip(): raise ValueError("Question must not be empty.")
    try: from PIL import Image, UnidentifiedImageError
    except ImportError as exc: raise RuntimeError("Pillow is required. Install with: pip install -e '.[multimodal]'.") from exc
    try: image = Image.open(BytesIO(data)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc: raise ValueError("Uploaded content is not a valid raster image.") from exc
    processor, model = _load_blip(); inputs = processor(image, question.strip(), return_tensors="pt")
    output = model.generate(**inputs, max_new_tokens=48)
    return {"question": question.strip(), "answer": processor.decode(output[0], skip_special_tokens=True), "model": "Salesforce/blip-vqa-base"}
