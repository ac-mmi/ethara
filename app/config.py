from __future__ import annotations

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)


def parse_cors_origins(value: str) -> list[str]:
    if not value or not value.strip():
        return []

    stripped = value.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        stripped = stripped[1:-1]

    return [origin.strip() for origin in stripped.split(",") if origin.strip()]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Core
    environment: str = "development"  # ENVIRONMENT
    log_level: str = "INFO"  # LOG_LEVEL
    web_concurrency: int = 2  # WEB_CONCURRENCY

    # App-specific
    database_url: str | None = None  # DATABASE_URL
    cors_origins: str = ""  # CORS_ORIGINS

    @field_validator("environment")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        return value.strip().upper()

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    def require_database_url(self) -> str:
        if self.database_url:
            return self.database_url

        if self.is_production:
            raise ValueError("DATABASE_URL must be set in production")

        return ""

    def resolved_cors_origins(self) -> list[str]:
        configured = parse_cors_origins(self.cors_origins)

        if self.is_production:
            if "*" in configured:
                raise ValueError("Wildcard CORS origin is not allowed in production")
            return configured

        # dev: allow local frontend by default + any explicitly configured origins
        return list(dict.fromkeys([*DEFAULT_DEV_ORIGINS, *configured]))


@lru_cache
def get_settings() -> Settings:
    return Settings()

