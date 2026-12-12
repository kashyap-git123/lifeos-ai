import io

import pytest
from docx import Document
from pypdf import PdfWriter

from lifeos_ai.services.document_parser import (
    DocumentParseError, chunk_text, clean_text, extract_text,
)


def test_extract_txt_and_clean_unicode_text():
    text, content_type = extract_text("notes.txt", b"  LifeOS   AI\n\n\nKnowledge\x00 base ")
    assert content_type == "text/plain"
    assert clean_text(text) == "LifeOS AI\n\nKnowledge base"


def test_extract_docx_paragraphs_and_tables():
    document = Document()
    document.add_paragraph("Personal knowledge management")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "RAG"
    table.cell(0, 1).text = "pgvector"
    output = io.BytesIO()
    document.save(output)
    text, content_type = extract_text("architecture.docx", output.getvalue())
    assert "Personal knowledge management" in text
    assert "RAG | pgvector" in text
    assert content_type.endswith("wordprocessingml.document")


def test_extract_pdf_text():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    output = io.BytesIO()
    writer.write(output)
    with pytest.raises(DocumentParseError, match="No extractable text"):
        extract_text("empty.pdf", output.getvalue())


def test_reject_unsupported_extension_and_oversized_upload():
    with pytest.raises(DocumentParseError, match="Only PDF"):
        extract_text("script.exe", b"data")
    with pytest.raises(DocumentParseError, match="10 MB"):
        extract_text("notes.txt", b"x" * (10 * 1024 * 1024 + 1))


def test_chunking_has_overlap_and_stable_indices():
    text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_text(text)
    assert len(chunks) > 1
    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))
    assert chunks[0].content[-30:] in chunks[1].content
