from pydantic_settings import BaseSettings
from pydantic import Field, model_validator
from typing import List, Optional
import os
from dotenv import load_dotenv; load_dotenv()

class Settings(BaseSettings):
    APP_NAME: str = "Predictive Maintenance Backend"
    APP_ENV: str = "dev"

    DATABASE_URL: Optional[str] = None

    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_MINUTES: int = 120

    # Logging configuration
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" or "text"

    # CORS configuration
    ALLOWED_ORIGINS: str = "*"

    # AI Service configuration
    AI_SERVICE_URL: str | None = None
    AI_SERVICE_TOKEN: str | None = None

    # MQTT configuration
    MQTT_BROKER_HOST: str | None = None
    MQTT_BROKER_PORT: str | None = None
    MQTT_TOPIC: str | None = None

    # Migration Secret
    MIGRATION_SECRET: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def resolve_database_url(cls, data):
        # Resolve database url from DATABASE_URL or POSTGRES_URL or POSTGRES_URL_NON_POOLING
        db_url = (
            data.get("DATABASE_URL")
            or os.getenv("DATABASE_URL")
            or os.getenv("POSTGRES_URL")
            or os.getenv("POSTGRES_URL_NON_POOLING")
        )
        if db_url:
            if db_url.startswith("postgres://"):
                db_url = db_url.replace("postgres://", "postgresql://", 1)
            data["DATABASE_URL"] = db_url
        return data

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()

