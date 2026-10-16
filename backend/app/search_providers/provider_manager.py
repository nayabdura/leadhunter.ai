from typing import List, Dict, Any
from app.services.browser_manager import BrowserManager
from app.core.logger import scraper_logger, error_logger
from app.search_providers.base_provider import BaseSearchProvider
from app.search_providers.google_maps import GoogleMapsProvider
from app.search_providers.google_search import GoogleSearchProvider
from app.search_providers.bing_search import BingSearchProvider
from app.search_providers.duckduckgo_search import DuckDuckGoProvider
from app.search_providers.brave_search import BraveSearchProvider

FAILOVER_ORDER = ["google_maps", "duckduckgo", "bing", "brave", "google"]


class SearchProviderManager:
    """Manages search engine providers with Google Maps as PRIMARY MODE for local SMBs,

    2 retries per provider, timeout handling, and automatic waterfall failover
    (Google Maps ➔ Google ➔ Bing ➔ DuckDuckGo ➔ Brave).
    """

    def __init__(self, browser_manager: BrowserManager):
        self.browser_manager = browser_manager
        self.providers: Dict[str, BaseSearchProvider] = {
            "google_maps": GoogleMapsProvider(browser_manager),
            "google": GoogleSearchProvider(browser_manager),
            "bing": BingSearchProvider(browser_manager),
            "duckduckgo": DuckDuckGoProvider(browser_manager),
            "brave": BraveSearchProvider(browser_manager),
        }

    async def search_with_failover(
        self, keyword: str, primary_provider: str = "google_maps", max_results: int = 30
    ) -> Dict[str, Any]:
        order = [primary_provider] + [p for p in FAILOVER_ORDER if p != primary_provider]
        collected_urls: List[str] = []
        successful_provider = None

        for provider_name in order:
            provider = self.providers.get(provider_name)
            if not provider:
                continue

            scraper_logger.info(f"SearchProviderManager: Querying provider '{provider_name}' for '{keyword}'...")
            retries = 0

            while retries < 2:
                retries += 1
                try:
                    urls = await provider.search(keyword, max_results=max_results)
                    if urls:
                        collected_urls = urls
                        successful_provider = provider_name
                        scraper_logger.info(
                            f"SearchProviderManager: Provider '{provider_name}' succeeded on attempt {retries} returning {len(urls)} URLs."
                        )
                        break
                    else:
                        scraper_logger.warning(
                            f"SearchProviderManager: Provider '{provider_name}' returned 0 URLs on attempt {retries}."
                        )
                except Exception as err:
                    error_logger.warning(
                        f"SearchProviderManager: Provider '{provider_name}' attempt {retries} failed with error: {err}"
                    )

            if collected_urls:
                break
            else:
                scraper_logger.warning(f"SearchProviderManager: Provider '{provider_name}' exhausted retries. Failing over to next engine...")

        return {
            "keyword": keyword,
            "provider_used": successful_provider or order[0],
            "urls": collected_urls,
            "success": len(collected_urls) > 0,
        }
