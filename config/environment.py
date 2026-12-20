import urllib.parse
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

LOCAL_POSTGRES_URL = "postgres://postgres:postgres@localhost"


class Settings(BaseSettings):
    APP_ENV: str = Field(default="development")
    BASE_URL: str = Field(default="http://localhost:8000")
    SECRET_KEY: str = Field(default="django-insecure-pythonph-dev-key-change-in-production")
    DEBUG: bool = Field(default=True)
    # NoDecode: env values may be JSON, CSV, or bare ("*") — parsed below.
    ALLOWED_HOSTS: Annotated[list[str], NoDecode] = Field(default=[])
    DATABASE_URL: str = Field(default=LOCAL_POSTGRES_URL)
    TRUSTED_ORIGINS: Annotated[list[str], NoDecode] = Field(default=[])

    @field_validator("ALLOWED_HOSTS", "TRUSTED_ORIGINS", mode="before")
    @classmethod
    def _parse_host_list(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if value.startswith("["):
                import json

                return json.loads(value)
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    SENTRY_DSN: str = Field(default="")

    # Cloudflare R2 (S3-compatible) media storage. Leave empty to fall back
    # to the local filesystem (MEDIA_ROOT).
    R2_ACCOUNT_ID: str = Field(default="")
    R2_ACCESS_KEY_ID: str = Field(default="")
    R2_SECRET_ACCESS_KEY: str = Field(default="")
    R2_BUCKET_NAME: str = Field(default="")
    R2_PUBLIC_URL: str = Field(default="")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
    )

    def get_allowed_hosts(self):
        return self.ALLOWED_HOSTS or [
            "localhost",
            "127.0.0.1",
            "python.ph",
            "www.python.ph",
        ]

    def get_trusted_origins(self):
        return self.TRUSTED_ORIGINS or [
            "http://localhost:8000",
            "http://127.0.0.1:8000",
            "https://python.ph",
            "https://www.python.ph",
        ]

    def get_db_config(self):
        url = urllib.parse.urlparse(self.DATABASE_URL)
        return {
            "NAME": urllib.parse.unquote(url.path.lstrip("/")),
            "HOST": url.hostname,
            "USER": urllib.parse.unquote(url.username or ""),
            "PASSWORD": urllib.parse.unquote(url.password or ""),
            "PORT": url.port or 5432,
            "OPTIONS": dict(urllib.parse.parse_qsl(url.query)),
        }

    def use_r2(self) -> bool:
        """Return True when all required Cloudflare R2 credentials are set."""
        return all(
            [
                self.R2_ACCOUNT_ID,
                self.R2_ACCESS_KEY_ID,
                self.R2_SECRET_ACCESS_KEY,
                self.R2_BUCKET_NAME,
            ]
        )


settings = Settings()
