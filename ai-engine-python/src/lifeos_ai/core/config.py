"""Typed settings loaded from environment variables and an optional .env file."""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="LIFEOS_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )
    service_name: str = "lifeos-ai-service"
    environment: str = "development"
    log_level: str = "INFO"
    internal_api_token: str | None = None
    database_url: str = ""
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:3b"
    embedding_model: str = "nomic-embed-text"
    embedding_dimensions: int = Field(default=768, ge=1, le=4096)
    ollama_timeout_seconds: float = Field(default=90.0, gt=0, le=600)
    ollama_num_ctx: int = Field(default=8192, ge=512, le=131072)
    planner_timezone: str = "Asia/Kolkata"
    planner_workday_start: str = "09:00"
    planner_workday_end: str = "17:00"
    mcp_servers_json: str = "[]"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
