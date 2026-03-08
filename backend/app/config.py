"""Application settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""

    database_url: str = 'postgresql://user:password@localhost:5432/evgg'
    openai_api_key: str = ''
    elasticsearch_url: str = 'http://localhost:9200'
    jwt_secret: str = 'your-secret-key'
    debug: bool = False
    
    # Security settings
    allowed_origins: str = 'http://localhost:3000,http://localhost:3001,http://localhost:8000,http://localhost:8001'
    rate_limit_per_minute: int = 100
    max_policy_size_bytes: int = 5_242_880  # 5 MB
    aggregation_threshold: int = 5

    class Config:
        env_file = '.env'
        env_file_encoding = 'utf-8'
    
    def get_allowed_origins(self) -> list[str]:
        """Parse CORS allowed origins from comma-separated string."""
        return [origin.strip() for origin in self.allowed_origins.split(',') if origin.strip()]


settings = Settings()
