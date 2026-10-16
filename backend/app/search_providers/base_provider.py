import random
import asyncio
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from app.services.browser_manager import BrowserManager
from app.core.logger import scraper_logger


class BaseSearchProvider(ABC):
    """Abstract Base Search Provider interface with rate-limiting and delay hooks."""

    def __init__(self, browser_manager: BrowserManager):
        self.browser_manager = browser_manager
        self.logger = scraper_logger

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the search provider (e.g. 'google', 'bing', 'duckduckgo')."""
        pass

    async def apply_rate_limit_delay(self, min_seconds: float = 3.0, max_seconds: float = 7.0) -> None:
        """Randomized rate-limiting wait interval between search queries to prevent IP blocking."""
        delay = round(random.uniform(min_seconds, max_seconds), 2)
        self.logger.info(f"Rate Limiter: Sleeping {delay}s before next search query...")
        await asyncio.sleep(delay)

    @abstractmethod
    async def search(self, keyword: str, max_results: int = 30) -> List[str]:
        """Execute search query for a keyword and return clean list of organic target site URLs."""
        pass
