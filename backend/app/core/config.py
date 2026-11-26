from typing import List, Optional, Union
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator, model_validator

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

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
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
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return ["*"]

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
