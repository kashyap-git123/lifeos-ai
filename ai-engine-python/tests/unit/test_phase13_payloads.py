import base64

import pytest
from fastapi import HTTPException

from lifeos_ai.services.phase13_multimodal import decode_payload


def test_decode_valid_base64():
    assert decode_payload(base64.b64encode(b"hello").decode(), 10) == b"hello"


def test_decode_rejects_invalid_base64():
    with pytest.raises(HTTPException) as exc:
        decode_payload("%%%", 10)
    assert exc.value.status_code == 422


def test_decode_enforces_payload_limit():
    with pytest.raises(HTTPException) as exc:
        decode_payload(base64.b64encode(b"123456").decode(), 5)
    assert exc.value.status_code == 413
