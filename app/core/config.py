"""
Configuration management for the Social Intelligence system.
Loads settings from environment variables with defaults.
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    # Server Configuration
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    RELOAD: bool = os.getenv("RELOAD", "false").lower() == "true"
    
    # Database Configuration
    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "social_intelligence")
    MONGODB_POOL_SIZE: int = int(os.getenv("MONGODB_POOL_SIZE", 10))
    
    # JWT Configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change_me_in_production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))
    JWT_REFRESH_EXPIRE_DAYS: int = int(os.getenv("JWT_REFRESH_EXPIRE_DAYS", 7))
    
    # External APIs
    SERP_API_KEY: str = os.getenv("SERP_API_KEY", "")
    APIFY_TOKEN: str = os.getenv("APIFY_TOKEN", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    SERP_API_BASE_URL: str = os.getenv("SERP_API_BASE_URL", "https://serpapi.com/search")
    
    # Cache Configuration
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", 3600))
    
    # Pipeline Configuration
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", 10))
    PIPELINE_TIMEOUT: int = int(os.getenv("PIPELINE_TIMEOUT", 300))
    MAX_WORKERS: int = int(os.getenv("MAX_WORKERS", 5))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/app.log")
    
    # Feature Flags
    ENABLE_SCRAPING: bool = os.getenv("ENABLE_SCRAPING", "true").lower() == "true"
    ENABLE_NLP: bool = os.getenv("ENABLE_NLP", "true").lower() == "true"
    ENABLE_PERSONALITY_ANALYSIS: bool = os.getenv("ENABLE_PERSONALITY_ANALYSIS", "true").lower() == "true"
    ENABLE_CACHING: bool = os.getenv("ENABLE_CACHING", "true").lower() == "true"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()