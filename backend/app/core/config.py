"""Application configuration."""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env", 
        case_sensitive=False,
        extra="ignore"  # Ignore extra fields like VITE_API_BASE_URL
    )

    # Database
    database_url: str = Field(
        default="sqlite:///./data/aidata.db",
        description="Database connection URL"
    )
    
    # Storage
    storage_path: str = Field(
        default="./data",
        description="Local storage path for datasets"
    )
    
    # LLM Configuration
    llm_provider: str = Field(
        default="openai",
        description="LLM provider (openai, azure, local)"
    )
    openai_api_key: Optional[str] = Field(
        default=None,
        description="OpenAI API key"
    )
    openai_model: str = Field(
        default="gpt-4-turbo-preview",
        description="OpenAI model name"
    )
    
    # Security & Limits
    max_fetch_size_mb: int = Field(
        default=150,
        description="Maximum file size to fetch (MB)"
    )
    allowed_domains: str = Field(
        default="*",
        description="Comma-separated list of allowed domains, or * for all"
    )
    
    # Processing
    max_preview_rows: int = Field(
        default=100,
        description="Maximum rows to show in preview"
    )
    
    @property
    def allowed_domains_list(self) -> List[str]:
        """Get allowed domains as a list."""
        if self.allowed_domains == "*":
            return []
        return [d.strip() for d in self.allowed_domains.split(",")]


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()