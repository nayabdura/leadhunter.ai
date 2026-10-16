import re
from typing import List, Set
from urllib.parse import urljoin, urlparse

# Subpaths likely to contain business contact info
CONTACT_KEYWORDS = [
    "contact",
    "contact-us",
    "contactus",
    "about",
    "about-us",
    "team",
    "impressum",
    "reach-us",
    "get-in-touch",
]


class ContactPageFinder:
    """Finder utility that inspects HTML links and extracts high-probability Contact/About URLs."""

    @staticmethod
    def find_contact_urls(base_url: str, html_content: str) -> List[str]:
        if not base_url or not html_content:
            return []

        contact_urls: Set[str] = set()
        base_domain = urlparse(base_url).netloc

        # Extract all href attributes
        href_matches = re.findall(r'href=["\']([^"\']+)["\']', html_content, re.IGNORECASE)

        for href in href_matches:
            full_url = urljoin(base_url, href)
            parsed = urlparse(full_url)

            # Ensure same domain context
            if parsed.netloc == base_domain:
                path_lower = parsed.path.lower()
                if any(kw in path_lower for kw in CONTACT_KEYWORDS):
                    contact_urls.add(full_url)

        return sorted(list(contact_urls))
