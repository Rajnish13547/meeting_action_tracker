"""Application settings, read from the environment and ``backend/.env``."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
API_PREFIX = "/api"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MAT_", env_file=BACKEND_DIR / ".env", extra="ignore"
    )

    cors_origins: str = ""
    """Comma-separated frontend addresses allowed to call the API from a browser."""

    @property
    def allowed_origins(self) -> list[str]:
        # A browser sends an origin without a trailing slash.
        origins = (item.strip().rstrip("/") for item in self.cors_origins.split(","))
        return [origin for origin in origins if origin]
