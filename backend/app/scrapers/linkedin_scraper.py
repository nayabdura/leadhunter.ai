from typing import Dict, Any, List
from app.scrapers.base import BaseScraper


class LinkedInScraper(BaseScraper):
    """LinkedIn business/company scraper plugin."""

    @property
    def name(self) -> str:
        return "linkedin_scraper"

    async def run(self, target_url: str, options: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        self.logger.info(f"Running LinkedInScraper plugin on: {target_url}")
        return []
