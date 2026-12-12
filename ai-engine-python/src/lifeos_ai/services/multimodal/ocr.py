"""OCR adapter for raster images using Tesseract."""
from io import BytesIO
from pathlib import Path
_ALLOWED = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}
def extract_text_from_image(data: bytes, filename: str = "image.png", language: str = "eng") -> dict:
    if not data: raise ValueError("Image upload is empty.")
    if Path(filename).suffix.lower() not in _ALLOWED: raise ValueError("Unsupported image extension. Use PNG, JPEG, TIFF, BMP or WEBP.")
    try:
        from PIL import Image, UnidentifiedImageError
        import pytesseract
    except ImportError as exc: raise RuntimeError("OCR dependencies missing. Install with: pip install -e '.[multimodal]'.") from exc
    try: image = Image.open(BytesIO(data)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc: raise ValueError("Uploaded content is not a valid raster image.") from exc
    try: text = pytesseract.image_to_string(image, lang=language)
    except Exception as exc: raise RuntimeError("Tesseract executable or requested language data is unavailable.") from exc
    return {"text": text.strip(), "engine": "tesseract", "language": language, "width": image.width, "height": image.height}
