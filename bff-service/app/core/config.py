from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Service URLs
    employee_service_url: str = "http://localhost:8101"
    benefits_service_url: str = "http://localhost:8102"

    # Redis for caching
    redis_url: str = "redis://localhost:6380"


    # Cache settings
    cache_ttl_seconds: int = 300  # 5 minutes
    cache_ttl_short_seconds: int = 60  # 1 minute

    # Rate limiting
    rate_limit_per_minute: int = 100

    # Field selection settings
    max_depth: int = 5  # Maximum depth for nested field selection
    max_fields: int = 50  # Maximum number of fields to select

    # Pagination defaults
    default_page_size: int = 20
    max_page_size: int = 100

    # Request timeout
    service_timeout_seconds: int = 10

    class Config:
        env_file = ".env"


settings = Settings()