from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from environment variables or the .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    groq_api_key: SecretStr
    groq_model_fast: str = "openai/gpt-oss-20b"
    groq_model_smart: str = "openai/gpt-oss-120b"
    adzuna_app_id: SecretStr
    adzuna_app_key: SecretStr
    frontend_origins: str = "http://localhost:3000"  # comma-separated


@lru_cache
def get_settings() -> Settings:
    return Settings()