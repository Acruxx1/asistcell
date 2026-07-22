import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://ai_user:ai_pass@localhost:5435/ai_service_db"
    LLM_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL_NAME: str = "gemma2:8b"
    LLM_TIMEOUT_SECONDS: int = 10
    BERT_CATEGORY_MODEL_PATH: str = "./trained_models/category_model"
    BERT_SENTIMENT_MODEL_PATH: str = "./trained_models/sentiment_model"
    IDENTITY_SERVICE_URL: str = "http://localhost:8001"
    TICKET_SERVICE_URL: str = "http://localhost:8002"
    PORT: int = 8003

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
