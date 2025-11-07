from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    books_csv_path: Path = Field(default=Path("data/raw/books.csv"))
    admin_username: str = Field(default="admin")
    admin_password: str = Field(default="changeme")
    jwt_secret: str = Field(default="change-this-secret")
    jwt_algorithm: str = Field(default="HS256")
    access_token_ttl: int = Field(default=900, ge=60)
    refresh_token_ttl: int = Field(default=3600 * 24, ge=600)
    log_path: Path = Field(default=Path("data/logs/api.log"))

    model_config = SettingsConfigDict(env_prefix="BOOKS_", env_file=".env", extra="ignore")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
