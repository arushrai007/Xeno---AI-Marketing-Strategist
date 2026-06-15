# core/config.py
# All configuration lives here. 
# pydantic-settings reads from environment variables automatically.
# If env var not set, uses the default value below.

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database — SQLite for local dev, PostgreSQL for production
    # SQLite: file-based, zero setup, perfect for development
    # PostgreSQL: production-grade, handles concurrent users
    DATABASE_URL: str = "sqlite+aiosqlite:///./xeno_crm.db"
    
   # Gemini
    GEMINI_API_KEY: str = ""

    # Model
    GEMINI_MODEL: str = "gemini-2.5-flash"  
    # Channel service URL — where we send campaigns
    CHANNEL_SERVICE_URL: str = "http://localhost:8001"
    
    # Our own callback URL — channel service calls this
    CRM_CALLBACK_URL: str = "http://localhost:8000/api/receipts/callback"
    
    # App settings
    APP_NAME: str = "Xeno AI Marketing Strategist"
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"  # reads from .env file in backend/


settings = Settings()
