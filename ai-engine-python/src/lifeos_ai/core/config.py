"""Typed settings loaded from environment variables and optional .env file."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LIFEOS_", env_file=".env", env_file_encoding="utf-8", extra="ignore")
    service_name: str = "lifeos-ai-service"
    environment: str = "development"
    log_level: str = "INFO"
    internal_api_token: str | None = None

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
