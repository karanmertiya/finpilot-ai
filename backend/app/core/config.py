from typing import List
from pydantic import model_validator
from pydantic_settings import BaseSettings

DEV_SECRET_KEY = "finpilot-local-dev-secret-change-before-production"

class Settings(BaseSettings):
    PROJECT_NAME: str = "FinPilot AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    # Security
    SECRET_KEY: str = DEV_SECRET_KEY
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = "sqlite:///./finpilot.db"

    # AI Configuration
    LLM_PROVIDER: str = "gemini"  # gemini, openai, groq, anthropic, mock
    LLM_MODEL: str = "gemini-2.5-flash"
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    # Embeddings
    EMBEDDING_PROVIDER: str = "local"  # local, gemini, openai
    EMBEDDING_MODEL: str = "text-embedding-004"
    SIMILARITY_THRESHOLD: float = 0.35
    MAX_RETRIEVAL_CHUNKS: int = 4

    # Agent constraints
    MAX_AGENT_STEPS: int = 5
    REQUEST_TIMEOUT_SECONDS: int = 30
    RATE_LIMIT_PER_MINUTE: int = 60

    # Documents & Uploads
    MAX_UPLOAD_FILE_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".txt", ".csv"]

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "ignore"

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.APP_ENV.lower() not in {"prod", "production"}:
            return self

        if self.DEBUG:
            raise ValueError("DEBUG must be false when APP_ENV is production.")
        if len(self.SECRET_KEY) < 32 or self.SECRET_KEY == DEV_SECRET_KEY:
            raise ValueError("Set SECRET_KEY to a unique random value of at least 32 characters in production.")
        if self.DATABASE_URL.lower().startswith("sqlite"):
            raise ValueError("Production requires a persistent PostgreSQL DATABASE_URL.")
        if not self.CORS_ORIGINS or "*" in self.CORS_ORIGINS:
            raise ValueError("Production CORS_ORIGINS must list the frontend origins; wildcard origins are not allowed.")

        return self

settings = Settings()
