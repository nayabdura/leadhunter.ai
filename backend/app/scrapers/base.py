from abc import ABC, abstractmethod
from typing import Dict, Any, List
from app.services.browser_manager import BrowserManager
from app.core.logger import scraper_logger


class BaseScraper(ABC):
    """Abstract base class for all plugin-based LeadHunter AI scrapers."""

    def __init__(self, browser_manager: BrowserManager):
        self.browser_manager = browser_manager
        self.logger = scraper_logger

    @property
    @abstractmethod
    def name(self) -> str:
        """Name identifier of the scraper plugin."""
        pass

    @abstractmethod
    async def run(self, target_url: str, options: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Run the scraper workflow on the target URL / query.

        Returns a list of extracted lead dictionaries.
        """
        pass
