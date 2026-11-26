import json
from typing import List, Optional, Union
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict
from pydantic import field_validator, model_validator
from typing_extensions import Annotated

DEV_DEFAULT_SECRET = "canteen-ai-dev-secret-key-change-in-production-2026"


class Settings(BaseSettings):
    PROJECT_NAME: str = "CanteenAI Backend API"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"  # development | production | test
    LOG_LEVEL: str = "INFO"
    API_PREFIX: str = "/api"
    API_V1_STR: str = "/api/v1"

    # Security
    SECRET_KEY: str = DEV_DEFAULT_SECRET
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database: SQLite default for local development, PostgreSQL for production
    DATABASE_URL: str = "sqlite:///./canteen_ai.db"

    # ML Integration
    CANTEEN_SAFETY_BUFFER_RATE: float = 0.08
    MODEL_ARTIFACT_PATH: Optional[str] = None
    EVALUATION_METRICS_PATH: Optional[str] = None

    # CORS (NoDecode lets validator accept JSON arrays, comma-separated URLs, or empty string)
    BACKEND_CORS_ORIGINS: Annotated[List[str], NoDecode] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
    ]

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, v: str) -> str:
        # Render / Heroku style postgres:// URLs must use postgresql:// for SQLAlchemy 2.x
        if isinstance(v, str) and v.startswith("postgres://"):
            return v.replace("postgres://", "postgresql://", 1)
        return v

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str], None]) -> List[str]:
        if isinstance(v, list):
            return [str(i).strip().rstrip("/") for i in v if str(i).strip()]
        if isinstance(v, str):
            raw = v.strip()
            if not raw:
                return []
            if raw.startswith("["):
                parsed = json.loads(raw)
                return [str(i).strip().rstrip("/") for i in parsed if str(i).strip()]
            return [i.strip().rstrip("/") for i in raw.split(",") if i.strip()]
        return []

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.ENVIRONMENT.lower() == "production" and self.SECRET_KEY == DEV_DEFAULT_SECRET:
            raise ValueError(
                "Insecure configuration: SECRET_KEY must be explicitly set via environment variable in production."
            )
        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
