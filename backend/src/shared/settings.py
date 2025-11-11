"""Application settings using Pydantic Settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Supabase configuration
    supabase_url: str
    supabase_key: str
    supabase_service_role_key: str | None = None
    database_url: str | None = None
    
    # API Keys (optional - users provide their own)
    openai_api_key: str | None = None
    tavily_api_key: str | None = None
    
    # Qdrant configuration
    qdrant_url: str = "http://localhost:6333"
    
    # Application settings
    app_name: str = "HeroAI Backend"
    app_version: str = "0.1.0"
    debug: bool = False
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


# Global settings instance
settings = Settings()

