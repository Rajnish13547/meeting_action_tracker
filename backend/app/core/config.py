"""Application settings, read from the environment and ``backend/.env``."""

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
SQLITE_PREFIX = "sqlite:///"
API_PREFIX = "/api"


def _default_database_url() -> str:
    return f"{SQLITE_PREFIX}{BACKEND_DIR / 'data' / 'mat.db'}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MAT_", env_file=BACKEND_DIR / ".env", extra="ignore"
    )

    database_url: str = Field(default_factory=_default_database_url)

    @field_validator("database_url")
    @classmethod
    def _resolve_relative_path(cls, url: str) -> str:
        """Resolve a relative SQLite path against ``backend/``, not the working directory."""
        if not url.startswith(SQLITE_PREFIX):
            raise ValueError("MAT_DATABASE_URL must be a sqlite:/// file URL.")
        path = Path(url.removeprefix(SQLITE_PREFIX))
        if str(path) in {"", ".", ":memory:"}:
            raise ValueError("MAT_DATABASE_URL must name a database file.")
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        return f"{SQLITE_PREFIX}{path}"
