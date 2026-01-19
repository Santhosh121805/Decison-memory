from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/decision_memory"
    REDIS_URL: str = "redis://localhost:6379/0"
    GROK_API_KEY: str = ""
    JWT_SECRET: str = "your-secret-key"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "chrome-extension://*"
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
