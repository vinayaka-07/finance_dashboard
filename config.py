"""
Application Configuration

I believe configuration should be:
1. Type-safe (thanks Pydantic!)
2. Environment-aware (dev vs prod)
3. Well-documented with sensible defaults
4. Easy to override without changing code

This config class handles all of that automatically.
"""
from pydantic_settings import BaseSettings
import secrets


class Settings(BaseSettings):
    """
    Central configuration for the entire application.
    
    I like to keep all settings in one place so it's easy to see
    what can be configured and what the defaults are.
    """
    
    # Basic App Info
    app_name: str = "Finance Dashboard API"
    app_version: str = "1.0.0"
    debug: bool = True  # Set to False in production
    
    # Security Settings
    # I generate a random key each time the app starts in development
    # In production, you should set this via environment variable
    secret_key: str = secrets.token_urlsafe(32)
    algorithm: str = "HS256"  # Standard JWT algorithm
    access_token_expire_minutes: int = 60 * 24  # 24 hours - good balance between security and UX
    
    # Database Configuration
    # SQLite for development, easy to switch to PostgreSQL in production
    database_url: str = "sqlite:///./finance.db"
    
    # Rate Limiting
    # 60 requests per minute seems reasonable for most use cases
    rate_limit_per_minute: int = 60

    class Config:
        """
        Pydantic configuration for environment variable support.
        
        This allows overriding any setting via environment variables
        or a .env file, which is perfect for different deployment
        environments (dev, staging, prod).
        """
        env_file = ".env"
        extra = "ignore"  # Ignore unknown env vars for cleaner errors


# Create a single settings instance that gets imported everywhere
# This is a singleton pattern that works really well for configuration
settings = Settings()
