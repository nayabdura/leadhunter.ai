from typing import Dict, Type
from app.scrapers.base import BaseScraper
from app.scrapers.google_search import GoogleSearchScraper
from app.scrapers.google_maps import GoogleMapsScraper
from app.scrapers.website_scraper import WebsiteScraper
from app.scrapers.linkedin_scraper import LinkedInScraper
from app.scrapers.directory_scraper import DirectoryScraper

SCRAPER_REGISTRY: Dict[str, Type[BaseScraper]] = {
    "google_search": GoogleSearchScraper,
    "google_maps": GoogleMapsScraper,
    "website_scraper": WebsiteScraper,
    "linkedin_scraper": LinkedInScraper,
    "directory_scraper": DirectoryScraper,
}

__all__ = [
    "BaseScraper",
    "GoogleSearchScraper",
    "GoogleMapsScraper",
    "WebsiteScraper",
    "LinkedInScraper",
    "DirectoryScraper",
    "SCRAPER_REGISTRY",
]
