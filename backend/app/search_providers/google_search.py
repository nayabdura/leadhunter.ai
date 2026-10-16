import re
import time
from typing import List
from urllib.parse import urlparse, parse_qs
from app.search_providers.base_provider import BaseSearchProvider

EXCLUDED_DOMAINS = {
    "google.com", "www.google.com", "youtube.com", "www.youtube.com",
    "wikipedia.org", "en.wikipedia.org", "facebook.com", "www.facebook.com",
    "twitter.com", "x.com", "linkedin.com", "www.linkedin.com",
    "amazon.com", "yelp.com", "www.yelp.com", "instagram.com", "googleusercontent.com"
}


class GoogleSearchProvider(BaseSearchProvider):
    """Google Search provider extracting organic website URLs with anti-detection delays."""

    @property
    def name(self) -> str:
        return "google"

    async def search(self, keyword: str, max_results: int = 30) -> List[str]:
        self.logger.info(f"GoogleSearchProvider: Searching Google for keyword '{keyword}'...")
        tab_id = f"google_search_{int(time.time() * 1000)}"

        await self.apply_rate_limit_delay(min_seconds=2.0, max_seconds=4.0)

        page = await self.browser_manager.create_tab(context_id="search_ctx", tab_id=tab_id)
        found_urls: List[str] = []

        try:
            search_url = f"https://www.google.com/search?q={keyword.replace(' ', '+')}&num=30"
            await self.browser_manager.navigate_with_retry(page, search_url)

            # Accept consent modal if present
            try:
                consent_btn = page.locator("button:has-text('Accept all'), button:has-text('I agree')")
                if await consent_btn.is_visible():
                    await consent_btn.click()
            except Exception:
                pass

            # Extract organic result anchors
            links = await page.eval_on_selector_all(
                "a[href]",
                "elements => elements.map(e => e.getAttribute('href'))"
            )

            for href in links:
                if not href:
                    continue

                target = href
                if "/url?q=" in href:
                    match = re.search(r"/url\?q=([^&]+)", href)
                    if match:
                        target = match.group(1)

                if target.startswith("http"):
                    parsed = urlparse(target)
                    domain = parsed.netloc.lower()
                    if domain and not any(ex in domain for ex in EXCLUDED_DOMAINS):
                        clean_url = f"{parsed.scheme}://{parsed.netloc}"
                        if clean_url not in found_urls:
                            found_urls.append(clean_url)

                        if len(found_urls) >= max_results:
                            break

            self.logger.info(f"GoogleSearchProvider: Extracted {len(found_urls)} organic target URLs for '{keyword}'.")
            return found_urls
        except Exception as e:
            self.logger.error(f"GoogleSearchProvider error for '{keyword}': {e}")
            return found_urls
        finally:
            await self.browser_manager.close_tab(tab_id)
