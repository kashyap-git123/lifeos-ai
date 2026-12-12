"""Authentication for trusted Java-to-Python requests."""

import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from lifeos_ai.core.config import Settings, get_settings


def require_internal_service_token(
    supplied_token: Annotated[str | None, Header(alias="X-Internal-Service-Token")] = None,
    settings: Settings = Depends(get_settings),
) -> None:
    expected = settings.internal_api_token
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Internal service authentication is not configured",
        )
    if not supplied_token or not secrets.compare_digest(supplied_token, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid internal service credentials"
        )
