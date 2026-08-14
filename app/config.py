import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    
    # Playwright configurations
    PLAYWRIGHT_HEADLESS: bool = True
    PLAYWRIGHT_SLOW_MO: int = 500
    # Use standard Chromium in Docker, Microsoft Edge locally on Windows
    PLAYWRIGHT_CHANNEL: str = "" if os.environ.get("RUNNING_IN_DOCKER") == "true" else "msedge"

    
    # Fallback to realistic mock data if scraping is blocked or fails
    FALLBACK_TO_MOCK: bool = True
    
    # HTTP requests config
    DEFAULT_TIMEOUT: int = 30  # seconds
    
    class Config:
        env_prefix = "SCRAPER_"

settings = Settings()
