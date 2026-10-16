import re
import time
from typing import List
from urllib.parse import urlparse, unquote
import httpx
from bs4 import BeautifulSoup
from app.search_providers.base_provider import BaseSearchProvider
from app.search_providers.google_search import EXCLUDED_DOMAINS
from app.validators import URLFilter

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


class DuckDuckGoProvider(BaseSearchProvider):
    """DuckDuckGo Search provider extracting organic search result URLs with Playwright

    and automatic direct HTML endpoint fallback.
    """

    @property
    def name(self) -> str:
        return "duckduckgo"

    async def search(self, keyword: str, max_results: int = 30) -> List[str]:
        self.logger.info(f"DuckDuckGoProvider: Searching DuckDuckGo for keyword '{keyword}'...")
        found_urls: List[str] = []

        # 1. Direct High-Speed HTML Request (Fast & bypasses client JS bloat)
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                resp = await client.post(
                    "https://html.duckduckgo.com/html/",
                    data={"q": keyword},
                    headers={"User-Agent": USER_AGENTS[0], "Accept-Language": "en-US,en;q=0.9"},
                )
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    for a_tag in soup.select("a.result__url, a.result__snippet, a.result__title"):
                        href = a_tag.get("href", "")
                        if "uddg=" in href:
                            m = re.search(r"uddg=([^&]+)", href)
                            if m:
                                href = unquote(m.group(1))

                        if href.startswith("http"):
                            parsed = urlparse(href)
                            domain = parsed.netloc.lower()
                            if domain and not any(ex in domain for ex in EXCLUDED_DOMAINS) and "duckduckgo.com" not in domain:
                                clean_url = f"{parsed.scheme}://{parsed.netloc}"
                                filter_res = URLFilter.evaluate_url(clean_url)
                                if filter_res["is_acceptable"] and clean_url not in found_urls:
                                    found_urls.append(clean_url)
                                    if len(found_urls) >= max_results:
                                        break
        except Exception as html_err:
            self.logger.debug(f"DuckDuckGoProvider direct HTML query note: {html_err}")

        if found_urls:
            self.logger.info(f"DuckDuckGoProvider: Extracted {len(found_urls)} organic target URLs for '{keyword}'.")
            return found_urls[:max_results]

        # 2. Browser Tab Fallback if direct HTML had 0 URLs
        tab_id = f"ddg_search_{int(time.time() * 1000)}"
        await self.apply_rate_limit_delay(min_seconds=1.0, max_seconds=2.0)
        page = await self.browser_manager.create_tab(context_id="search_ctx", tab_id=tab_id)

        try:
            await page.set_extra_http_headers({
                "User-Agent": USER_AGENTS[0],
                "Accept-Language": "en-US,en;q=0.9",
            })

            search_url = f"https://duckduckgo.com/?q={keyword.replace(' ', '+')}&ia=web"
            await self.browser_manager.navigate_with_retry(page, search_url)
            await page.wait_for_timeout(2000)

            links = await page.eval_on_selector_all(
                "a[data-testid='result-title-a'], a.result__url, article a[href]",
                "elements => elements.map(e => e.getAttribute('href'))"
            )

            for href in links:
                if not href:
                    continue

                target = href
                if "uddg=" in href:
                    match = re.search(r"uddg=([^&]+)", href)
                    if match:
                        target = unquote(match.group(1))

                if target.startswith("http"):
                    parsed = urlparse(target)
                    domain = parsed.netloc.lower()
                    if domain and not any(ex in domain for ex in EXCLUDED_DOMAINS) and "duckduckgo.com" not in domain:
                        clean_url = f"{parsed.scheme}://{parsed.netloc}"
                        filter_res = URLFilter.evaluate_url(clean_url)
                        if filter_res["is_acceptable"] and clean_url not in found_urls:
                            found_urls.append(clean_url)

                        if len(found_urls) >= max_results:
                            break

            self.logger.info(f"DuckDuckGoProvider: Extracted {len(found_urls)} organic target URLs via browser for '{keyword}'.")
            return found_urls[:max_results]
        except Exception as e:
            self.logger.error(f"DuckDuckGoProvider error for '{keyword}': {e}")
            return found_urls
        finally:
            await self.browser_manager.close_tab(tab_id)
