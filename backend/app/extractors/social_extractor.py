import re
from typing import Dict, Optional

# Social media URL regex patterns
PATTERNS = {
    "linkedin": re.compile(
        r"https?://(?:www\.)?linkedin\.com/(?:company|in)/[a-zA-Z0-9_-]+/?",
        re.IGNORECASE,
    ),
    "facebook": re.compile(
        r"https?://(?:www\.)?facebook\.com/[a-zA-Z0-9._-]+/?", re.IGNORECASE
    ),
    "instagram": re.compile(
        r"https?://(?:www\.)?instagram\.com/[a-zA-Z0-9._-]+/?", re.IGNORECASE
    ),
    "twitter": re.compile(
        r"https?://(?:www\.)?(?:twitter|x)\.com/[a-zA-Z0-9_]+/?", re.IGNORECASE
    ),
    "youtube": re.compile(
        r"https?://(?:www\.)?youtube\.com/(?:c/|user/|channel/|@)?[a-zA-Z0-9_-]+/?",
        re.IGNORECASE,
    ),
}


class SocialExtractor:
    """Extractor for official company social profiles (LinkedIn, Facebook, Instagram, Twitter/X, YouTube)."""

    @staticmethod
    def extract_socials(html_content: str) -> Dict[str, Optional[str]]:
        if not html_content:
            return {
                "linkedin": None,
                "facebook": None,
                "instagram": None,
                "twitter": None,
                "youtube": None,
            }

        results: Dict[str, Optional[str]] = {}

        for platform, pattern in PATTERNS.items():
            matches = pattern.findall(html_content)
            if matches:
                # Deduplicate and pick the cleanest URL match
                results[platform] = matches[0].rstrip("/")
            else:
                results[platform] = None

        return results
