"""Application settings loaded from the environment (and local .env file).

Supplier integrations are intentionally disabled in this scaffold. Setting the
``*_ENABLED`` flags cannot activate them: the adapters always report
``implemented=false`` and raise if a call is attempted.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the F5 reservation API."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./f5_local.db"
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_MINUTES: int = 20
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    EXPEDIA_RAPID_ENABLED: bool = False
    RATEHAWK_ENABLED: bool = False

    @property
    def cors_origins(self) -> list[str]:
        """CORS origins as a list, parsed from the comma-separated setting."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
