import re
import time
from typing import List
from urllib.parse import urlparse
from app.search_providers.base_provider import BaseSearchProvider
from app.search_providers.google_search import EXCLUDED_DOMAINS


class BraveSearchProvider(BaseSearchProvider):
    """Brave Search backup provider extracting organic search result URLs."""

    @property
    def name(self) -> str:
        return "brave"

    async def search(self, keyword: str, max_results: int = 30) -> List[str]:
        self.logger.info(f"BraveSearchProvider: Searching Brave Search for keyword '{keyword}'...")
        tab_id = f"brave_search_{int(time.time() * 1000)}"

        await self.apply_rate_limit_delay(min_seconds=1.5, max_seconds=3.0)

        page = await self.browser_manager.create_tab(context_id="search_ctx", tab_id=tab_id)
        found_urls: List[str] = []

        try:
            search_url = f"https://search.brave.com/search?q={keyword.replace(' ', '+')}"
            await self.browser_manager.navigate_with_retry(page, search_url)

            raw_hrefs = await page.eval_on_selector_all(
                "a[href]",
                "elements => elements.map(e => e.getAttribute('href'))"
            )

            for href in raw_hrefs:
                if href and href.startswith("http"):
                    parsed = urlparse(href)
                    domain = parsed.netloc.lower()
                    if domain and not any(ex in domain for ex in EXCLUDED_DOMAINS) and "brave.com" not in domain:
                        clean_url = f"{parsed.scheme}://{parsed.netloc}"
                        if clean_url not in found_urls:
                            found_urls.append(clean_url)

                        if len(found_urls) >= max_results:
                            break

            self.logger.info(f"BraveSearchProvider: Extracted {len(found_urls)} organic target URLs for '{keyword}'.")
            return found_urls
        except Exception as e:
            self.logger.error(f"BraveSearchProvider error for '{keyword}': {e}")
            return found_urls
        finally:
            await self.browser_manager.close_tab(tab_id)
