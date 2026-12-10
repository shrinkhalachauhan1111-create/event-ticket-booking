"""runtime configuration, read from environment variables or backend/.env."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./booking.db"
    jwt_secret: str = Field(default="dev-only-secret-change-me-in-production-please", min_length=32)
    jwt_expires_minutes: int = Field(default=60, gt=0)
    # bcrypt cost factor; each +1 doubles hashing time. 12 is a sensible production default
    bcrypt_rounds: int = Field(default=12, ge=4, le=16)
    cors_origins: list[str] = ["http://localhost:5173"]
