from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os

class Settings(BaseSettings):
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # App
    APP_NAME: str = "Production AI Agent"
    APP_VERSION: str = "1.0.0"

    # LLM
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o-mini"

    # Security
    AGENT_API_KEY: str = "dev-key-change-me"
    JWT_SECRET: str = "dev-jwt-secret"
    ALLOWED_ORIGINS: List[str] = ["*"]

    # Rate limiting (req/min per user)
    RATE_LIMIT_PER_MINUTE: int = 10

    # Budget (Monthly USD per user)
    MONTHLY_BUDGET_USD: float = 10.0

    # Storage
    REDIS_URL: str = "redis://localhost:6379/0"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

settings = Settings()
