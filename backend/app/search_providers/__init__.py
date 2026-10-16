from app.search_providers.base_provider import BaseSearchProvider
from app.search_providers.google_maps import GoogleMapsProvider
from app.search_providers.google_search import GoogleSearchProvider
from app.search_providers.bing_search import BingSearchProvider
from app.search_providers.duckduckgo_search import DuckDuckGoProvider
from app.search_providers.brave_search import BraveSearchProvider
from app.search_providers.provider_manager import SearchProviderManager

SEARCH_PROVIDER_REGISTRY = {
    "google_maps": GoogleMapsProvider,
    "google": GoogleSearchProvider,
    "bing": BingSearchProvider,
    "duckduckgo": DuckDuckGoProvider,
    "brave": BraveSearchProvider,
}

__all__ = [
    "BaseSearchProvider",
    "GoogleMapsProvider",
    "GoogleSearchProvider",
    "BingSearchProvider",
    "DuckDuckGoProvider",
    "BraveSearchProvider",
    "SearchProviderManager",
    "SEARCH_PROVIDER_REGISTRY",
]
