# ─────────────────────────────────────────────────────────────
#  config.py  –  Application Settings & Environment Configuration
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Reads environment variables from .env file using Pydantic BaseSettings.
#    Provides strongly-typed settings across the application.
# ─────────────────────────────────────────────────────────────

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings Class.
    Reads values from .env file automatically.
    """

    # Database connection URL string (PostgreSQL)
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/cms_db"

    # Cryptographic secret key used to sign JWT tokens
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"

    # JWT Signing algorithm (HS256 is HMAC SHA-256)
    ALGORITHM: str = "HS256"

    # Expiry time for short-lived JWT Access Token (in minutes)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15

    # Expiry time for long-lived JWT Refresh Token (in days)
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS Allowed Origins list (comma separated or JSON string)
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Pydantic v2 configuration to read .env file
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Singleton instance of settings to import across the app
settings = Settings()
