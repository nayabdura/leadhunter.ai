import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    PROJECT_NAME: str = "LeadHunter AI"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./leadhunter.db"

    # Browser & Playwright Settings
    HEADLESS: bool = True
    BROWSER_TIMEOUT: int = 30000
    SLOW_MO: float = 0.0
    MAX_CONCURRENT_PAGES: int = 5
    USER_AGENT: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
    DOWNLOADS_DIR: str = os.path.join(os.getcwd(), "downloads")
    SESSIONS_DIR: str = os.path.join(os.getcwd(), "sessions")
    SCREENSHOTS_DIR: str = os.path.join(os.getcwd(), "screenshots")

    # Proxy Hook Architecture (Disabled by default, ready for future extension)
    USE_PROXIES: bool = False
    PROXY_LIST: List[str] = []

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # Security & API Credentials
    SECURITY_ENABLED: bool = True
    API_KEY: str = "lh_live_secret_key_8899"
    ADMIN_API_KEY: str = "admin_master_lead_hunter_secure_2026"
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 120
    CRAWLER_RATE_LIMIT_PER_MINUTE: int = 25

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# Ensure required directories exist
for path_dir in [settings.DOWNLOADS_DIR, settings.SESSIONS_DIR, settings.SCREENSHOTS_DIR]:
    os.makedirs(path_dir, exist_ok=True)
