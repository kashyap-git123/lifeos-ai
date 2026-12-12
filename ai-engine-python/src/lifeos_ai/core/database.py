"""Small synchronous PostgreSQL boundary; every query is scoped by trusted user_id."""

from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from lifeos_ai.core.config import get_settings


@contextmanager
def connection():
    settings = get_settings()
    if not settings.database_url:
        raise RuntimeError("LIFEOS_DATABASE_URL is not configured")
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        yield conn
