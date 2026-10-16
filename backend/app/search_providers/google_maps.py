import asyncio
from typing import List
from urllib.parse import quote_plus, urlparse
from app.search_providers.base_provider import BaseSearchProvider
from app.validators import URLFilter


class GoogleMapsProvider(BaseSearchProvider):
    """Google Maps Search Provider (PRIMARY MODE) extracting real local SMB business websites,

    with dynamic feed scrolling to harvest large batches of real local targets.
    """

    @property
    def name(self) -> str:
        return "google_maps"

    async def search(self, keyword: str, max_results: int = 30) -> List[str]:
        self.logger.info(f"GoogleMapsProvider: Searching Google Maps (PRIMARY MODE) for keyword '{keyword}'...")
        tab_id = f"maps_search_{int(asyncio.get_event_loop().time() * 1000)}"
        page = await self.browser_manager.create_tab(context_id="search_ctx", tab_id=tab_id)

        try:
            await self.apply_rate_limit_delay(1.5, 3.0)
            search_url = f"https://www.google.com/maps/search/{quote_plus(keyword)}"
            await page.goto(search_url, wait_until="domcontentloaded", timeout=20000)

            try:
                await page.wait_for_selector("a[href*='/maps/place/'], div[role='feed']", timeout=8000)
            except Exception:
                self.logger.warning("GoogleMapsProvider: Feed selector timeout. Reading links...")

            extracted_urls: List[str] = []

            # Scroll feed iteratively to load multiple pages of local businesses
            scroll_attempts = 0
            max_scrolls = 4 if max_results > 10 else 2

            while scroll_attempts < max_scrolls and len(extracted_urls) < max_results:
                scroll_attempts += 1

                # Extract currently rendered website anchors
                website_elements = await page.eval_on_selector_all(
                    "a[data-value='Website'], a[aria-label*='Website'], a[aria-label*='website']",
                    "elements => elements.map(e => e.href)"
                )

                for u in website_elements:
                    if u and u.startswith("http"):
                        clean_u = u
                        if "google.com/url?q=" in clean_u:
                            clean_u = clean_u.split("google.com/url?q=")[1].split("&")[0]

                        filter_res = URLFilter.evaluate_url(clean_u)
                        if filter_res["is_acceptable"] and clean_u not in extracted_urls:
                            extracted_urls.append(clean_u)

                # Scroll the feed container downwards to trigger lazy loading of more places
                try:
                    await page.evaluate("""() => {
                        const feed = document.querySelector("div[role='feed']");
                        if (feed) {
                            feed.scrollBy(0, 1600);
                        } else {
                            window.scrollBy(0, 1000);
                        }
                    }""")
                    await page.wait_for_timeout(1000)
                except Exception:
                    break

            # Fallback if no specific website buttons were found
            if not extracted_urls:
                all_links = await page.eval_on_selector_all("a[href]", "elements => elements.map(e => e.href)")
                for l in all_links:
                    if l and l.startswith("http"):
                        domain = urlparse(l).netloc.lower()
                        if "google.com" not in domain and "gstatic.com" not in domain:
                            filter_res = URLFilter.evaluate_url(l)
                            if filter_res["is_acceptable"] and l not in extracted_urls:
                                extracted_urls.append(l)

            self.logger.info(f"GoogleMapsProvider: Extracted {len(extracted_urls[:max_results])} organic SMB business URLs for '{keyword}'.")
            return extracted_urls[:max_results]
        except Exception as e:
            self.logger.error(f"GoogleMapsProvider search error for '{keyword}': {e}")
            return []
        finally:
            await self.browser_manager.close_tab(tab_id)
