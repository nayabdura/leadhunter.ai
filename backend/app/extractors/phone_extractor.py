import re
from typing import List, Set

# Regex patterns for international and US standard phone formats
PHONE_PATTERNS = [
    # tel: links
    re.compile(r'href=["\']tel:([^"\']+)["\']', re.IGNORECASE),
    # E.164 and international: +1-800-555-0199, +44 20 7946 0912
    re.compile(r"\+\d{1,4}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}"),
    # US Standard: (800) 555-0199, 800-555-0199, 800.555.0199
    re.compile(r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"),
]


class PhoneExtractor:
    """Production-grade phone number extractor for website DOM structures."""

    @staticmethod
    def extract_phones(html_content: str) -> List[str]:
        if not html_content:
            return []

        phones: Set[str] = set()

        for pattern in PHONE_PATTERNS:
            matches = pattern.findall(html_content)
            for match in matches:
                clean_phone = re.sub(r"[^\d+]", "", match.strip())
                # Ignore numbers that are too short (less than 7 digits) or too long (more than 15 digits)
                digits_only = re.sub(r"\D", "", clean_phone)
                if 7 <= len(digits_only) <= 15:
                    phones.add(match.strip())

        return sorted(list(phones))
