"""runtime configuration, read from environment variables or backend/.env."""

from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./booking.db"
    jwt_secret: str = Field(default="dev-only-secret-change-me-in-production-please", min_length=32)
    jwt_expires_minutes: int = Field(default=60, gt=0)
    # bcrypt cost factor; each +1 doubles hashing time. 12 is a sensible production default
    bcrypt_rounds: int = Field(default=12, ge=4, le=16)
    # NoDecode: read CORS_ORIGINS as a plain comma-separated string instead of json
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:5173"]
    log_level: str = "INFO"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value
