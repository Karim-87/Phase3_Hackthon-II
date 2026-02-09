from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application configuration from environment variables."""

    # OpenAI
    OPENAI_API_KEY: str

    # Database
    DATABASE_URL: str

    # Authentication
    AUTH_SECRET: str
    AUTH_ISSUER: str = "https://auth.example.com"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000"

    # Application
    DEBUG: bool = False

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


settings = Settings()
