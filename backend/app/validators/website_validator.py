from urllib.parse import urlparse
from typing import Dict, Any


class WebsiteValidator:
    """Validates website URLs, normalizes HTTP/HTTPS schemes, and checks domain structure."""

    @staticmethod
    def validate_website(url: str) -> Dict[str, Any]:
        if not url or not isinstance(url, str):
            return {"is_valid": False, "reason": "Empty URL"}

        url_clean = url.strip()
        if not url_clean.startswith(("http://", "https://")):
            url_clean = f"https://{url_clean}"

        try:
            parsed = urlparse(url_clean)
            domain = parsed.netloc or parsed.path.split("/")[0]

            if not domain or "." not in domain or len(domain) < 4:
                return {"is_valid": False, "reason": "Malformed domain name"}

            # Remove www prefix for standardized domain checking
            clean_domain = domain.lower().replace("www.", "")

            return {
                "is_valid": True,
                "normalized_url": url_clean,
                "domain": clean_domain,
                "is_secure": url_clean.startswith("https://"),
                "reason": "Valid website URL",
            }
        except Exception as e:
            return {"is_valid": False, "reason": f"URL parsing error: {str(e)}"}
