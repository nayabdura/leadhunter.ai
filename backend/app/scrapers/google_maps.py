from typing import Dict, Any, List
from app.scrapers.base import BaseScraper


class GoogleMapsScraper(BaseScraper):
    """Google Maps business listings scraper plugin."""

    @property
    def name(self) -> str:
        return "google_maps"

    async def run(self, target_url: str, options: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        self.logger.info(f"Running GoogleMapsScraper plugin on: {target_url}")
        return []
