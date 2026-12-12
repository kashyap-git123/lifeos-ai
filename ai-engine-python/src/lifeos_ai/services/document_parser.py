"""Safe text extraction for supported document formats."""

import re
from io import BytesIO
from pathlib import PurePath

from docx import Document as DocxDocument
from fastapi import HTTPException
from pypdf import PdfReader

MAX_EXTRACTED_CHARS = 2_000_000


def extract_text(filename: str, raw: bytes) -> str:
    suffix = PurePath(filename).suffix.lower()
    try:
        if suffix == ".txt":
            text = raw.decode("utf-8-sig")
        elif suffix == ".pdf":
            reader = PdfReader(BytesIO(raw), strict=True)
            if reader.is_encrypted:
                raise HTTPException(422, "Encrypted PDFs are not supported")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif suffix == ".docx":
            document = DocxDocument(BytesIO(raw))
            text = "\n".join(p.text for p in document.paragraphs)
            for table in document.tables:
                text += "\n" + "\n".join(
                    " | ".join(c.text for c in row.cells) for row in table.rows
                )
        else:
            raise HTTPException(415, "Only PDF, DOCX and TXT files are supported")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(422, "The document could not be parsed") from exc
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        raise HTTPException(422, "No readable text was found in the document")
    if len(text) > MAX_EXTRACTED_CHARS:
        raise HTTPException(413, "Extracted document text exceeds the 2 MB text limit")
    return text


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    if chunk_size < 200 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunking configuration")
    words = text.split()
    chunks, current, length = [], [], 0
    for word in words:
        if current and length + len(word) + 1 > chunk_size:
            chunks.append(" ".join(current))
            carry, carry_len = [], 0
            for previous in reversed(current):
                if carry_len + len(previous) + 1 > overlap:
                    break
                carry.insert(0, previous)
                carry_len += len(previous) + 1
            current, length = carry, carry_len
        current.append(word)
        length += len(word) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks
