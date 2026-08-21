"""Application configuration from environment variables."""

from __future__ import annotations

import json
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from .env file."""

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── Database ──────────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://deadlock:deadlock_dev@localhost:5432/deadlock"

    # ── Redis ─────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── AI Provider API Keys ──────────────────────────────────────────
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    DEEPGRAM_API_KEY: str = ""

    # ── Provider Selection ────────────────────────────────────────────
    TRANSCRIPTION_PRIMARY: str = "whisper"
    TRANSCRIPTION_FALLBACK: str = "deepgram"
    VISION_PRIMARY: str = "gemini"
    VISION_FALLBACK: str = "openai_vision"
    EXTRACTION_PRIMARY: str = "gemini"
    EXTRACTION_FALLBACK: str = "openai"
    REASONING_PRIMARY: str = "gemini"
    REASONING_FALLBACK: str = "openai"
    # Verification MUST differ from reasoning primary for independence
    VERIFICATION_PRIMARY: str = "openai"
    VERIFICATION_FALLBACK: str = "gemini"

    # ── Embedding ─────────────────────────────────────────────────────
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSIONS: int = 1536

    # ── Application ───────────────────────────────────────────────────
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 50
    CORS_ORIGINS: str = '["http://localhost:3000"]'
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    # ── Provider Resilience ───────────────────────────────────────────
    PROVIDER_TIMEOUT_S: int = 120
    PROVIDER_MAX_RETRIES: int = 3
    PROVIDER_BACKOFF_BASE: float = 2.0

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse CORS_ORIGINS from JSON string to list."""
        if isinstance(self.CORS_ORIGINS, list):
            return self.CORS_ORIGINS
        try:
            return json.loads(self.CORS_ORIGINS)
        except (json.JSONDecodeError, TypeError):
            return ["http://localhost:3000"]

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()


settings = get_settings()
