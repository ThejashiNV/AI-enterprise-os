"""Application settings, loaded from environment / .env.

Single source of truth for configuration. Imported everywhere via
`get_settings()` so tests can override and the value is cached.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "local"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = "postgresql+psycopg://aeos:aeos@localhost:5432/aeos"

    temporal_host: str = "localhost"
    temporal_port: int = 7233
    temporal_namespace: str = "default"
    temporal_task_queue: str = "missions"

    dev_auth_secret: str = "change-me-in-prod"
    dev_user_email: str = "dev@aeos.local"

    llm_api_key: str = ""
    llm_model: str = "claude-opus-4-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
