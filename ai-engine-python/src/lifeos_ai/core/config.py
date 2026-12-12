"""Typed settings loaded from environment variables and an optional .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="LIFEOS_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )
    service_name: str = "lifeos-ai-service"
    environment: str = "development"
    log_level: str = "INFO"
    internal_api_token: str | None = None
    database_url: str | None = None
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:3b"
    vision_model: str = "llava:7b"
    ollama_timeout_seconds: float = 90.0
    ollama_num_ctx: int = 8192
    embedding_model: str = "nomic-embed-text"
    embedding_dimensions: int = 768
    planner_timezone: str = "UTC"
    planner_workday_start: str = "09:00"
    planner_workday_end: str = "17:00"
    agent_checkpoint_path: str = "./data/agent-checkpoints.sqlite3"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
