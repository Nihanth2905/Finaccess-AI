from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FinAccess AI"
    api_prefix: str = "/api"
    frontend_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:5174,http://127.0.0.1:5174"
    )
    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/finaccess"
    )
    llm_provider: Literal["openai", "groq", "local"] = "openai"
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = "gpt-4o-mini"
    max_upload_mb: int = Field(default=10, ge=1, le=50)
    tesseract_cmd: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        """Allow local development and the deployed Render frontend origin."""
        configured_origins = [
            origin.strip().rstrip("/")
            for origin in self.frontend_origins.split(",")
            if origin.strip()
        ]
        deployed_frontend = "https://finaccess-ai-1.onrender.com"
        return list(dict.fromkeys([*configured_origins, deployed_frontend]))


@lru_cache
def get_settings() -> Settings:
    return Settings()
