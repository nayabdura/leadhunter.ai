import re
from typing import List
from urllib.parse import urljoin

ABOUT_PATTERNS = [
    r"href=['\"]([^'\"]*about[^'\"]*)['\"]",
    r"href=['\"]([^'\"]*our-team[^'\"]*)['\"]",
    r"href=['\"]([^'\"]*company[^'\"]*)['\"]",
    r"href=['\"]([^'\"]*who-we-are[^'\"]*)['\"]",
]


class AboutPageFinder:
    """Finds About Us page URLs from website HTML content using lightweight regex matching."""

    @staticmethod
    def find_about_urls(base_url: str, html_content: str) -> List[str]:
        if not html_content:
            return []

        found_urls: List[str] = []
        for pattern in ABOUT_PATTERNS:
            matches = re.findall(pattern, html_content, re.I)
            for m in matches:
                full_url = urljoin(base_url, m)
                if full_url not in found_urls and full_url.startswith("http"):
                    found_urls.append(full_url)

        return found_urls
