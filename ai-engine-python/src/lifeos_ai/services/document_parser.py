"""Safe, bounded PDF/DOCX/TXT extraction and deterministic text chunking."""
import io
import re
import unicodedata
from dataclasses import dataclass

from docx import Document as WordDocument
from pypdf import PdfReader

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 180


class DocumentParseError(ValueError):
    """Raised when a document cannot be safely extracted."""


@dataclass(frozen=True)
class ParsedChunk:
    content: str
    page: int | None
    chunk_index: int


def extract_text(filename: str, data: bytes) -> tuple[str, str]:
    if not data:
        raise DocumentParseError("The uploaded document is empty.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise DocumentParseError("Documents must be 10 MB or smaller.")
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in ALLOWED_EXTENSIONS:
        raise DocumentParseError("Only PDF, DOCX and TXT files are supported.")
    try:
        if extension == ".pdf":
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise DocumentParseError("Password-protected PDFs are not supported.")
            pages = []
            for number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                if text.strip():
                    pages.append((number, text))
            extracted = "\n\n".join(f"[Page {number}]\n{text}" for number, text in pages)
            if not extracted.strip():
                raise DocumentParseError("No extractable text was found in this PDF.")
            return extracted, "application/pdf"
        if extension == ".docx":
            document = WordDocument(io.BytesIO(data))
            paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
            for table in document.tables:
                for row in table.rows:
                    paragraphs.append(" | ".join(cell.text for cell in row.cells))
            extracted = "\n".join(paragraphs)
            if not extracted.strip():
                raise DocumentParseError("No extractable text was found in this DOCX.")
            return extracted, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        return data.decode("utf-8-sig"), "text/plain"
    except DocumentParseError:
        raise
    except Exception as exc:
        raise DocumentParseError("The file could not be parsed. Check that it is a valid PDF, DOCX or UTF-8 TXT file.") from exc


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n".join(line.strip() for line in text.splitlines()).strip()


def chunk_text(text: str) -> list[ParsedChunk]:
    cleaned = clean_text(text)
    if not cleaned:
        raise DocumentParseError("The document contains no usable text after cleaning.")
    chunks: list[ParsedChunk] = []
    start = 0
    while start < len(cleaned):
        end = min(start + CHUNK_SIZE, len(cleaned))
        if end < len(cleaned):
            boundary = cleaned.rfind(" ", start + CHUNK_SIZE // 2, end)
            if boundary > start:
                end = boundary
        content = cleaned[start:end].strip()
        if content:
            page_match = re.search(r"\[Page (\d+)\]", content[:40])
            chunks.append(ParsedChunk(content, int(page_match.group(1)) if page_match else None, len(chunks)))
        if end >= len(cleaned):
            break
        start = max(start + 1, end - CHUNK_OVERLAP)
    return chunks
