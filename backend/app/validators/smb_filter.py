import re
from typing import Dict, Any, Tuple
from urllib.parse import urlparse

# Aggregators, directories, and lead generation portals
DIRECTORY_DOMAINS = {
    "angi.com", "www.angi.com", "yelp.com", "www.yelp.com", "bbb.org", "www.bbb.org",
    "homeadvisor.com", "www.homeadvisor.com", "thumbtack.com", "www.thumbtack.com",
    "yellowpages.com", "www.yellowpages.com", "superpages.com", "www.superpages.com",
    "mapquest.com", "www.mapquest.com", "houzz.com", "www.houzz.com", "porch.com", "www.porch.com",
    "bark.com", "www.bark.com", "buildzoom.com", "www.buildzoom.com", "nextdoor.com"
}

# Big Tech & Social Platforms
BIG_TECH_DOMAINS = {
    "google.com", "www.google.com", "youtube.com", "www.youtube.com",
    "facebook.com", "www.facebook.com", "instagram.com", "www.instagram.com",
    "twitter.com", "www.twitter.com", "x.com", "www.x.com", "linkedin.com", "www.linkedin.com",
    "wikipedia.org", "en.wikipedia.org", "amazon.com", "www.amazon.com", "apple.com"
}

# Major News & Media Publishers
NEWS_DOMAINS = {
    "nytimes.com", "cnn.com", "forbes.com", "bloomberg.com", "washingtonpost.com",
    "wsj.com", "huffpost.com", "reuters.com", "usatoday.com", "businessinsider.com",
    "cbsnews.com", "foxnews.com", "nbcnews.com"
}

# Known National Enterprises & Franchise Brands (Not ideal SMB cold outreach prospects)
NATIONAL_ENTERPRISES = {
    "serviceexperts.com", "homedepot.com", "lowes.com", "servicemaster.com",
    "mrrooter.com", "rotorooter.com", "benjaminfranklinplumbing.com", "bakerroofing.com",
    "tectaamerica.com", "morganmorgan.com", "aspendental.com"
}


class SMBFilter:
    """SMB Qualification Filter ensuring lead pipeline prioritizes real independent local SMBs

    and excludes aggregators, directories, national franchises, news, and .gov/.edu TLDs.
    """

    @staticmethod
    def qualify_smb_website(url: str) -> Dict[str, Any]:
        if not url:
            return {"is_qualified": False, "reason": "Empty URL", "domain": ""}

        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        if not domain:
            domain = url.split("/")[0].lower()

        # Remove www prefix for matching
        clean_domain = domain[4:] if domain.startswith("www.") else domain

        # 1. TLD Filter (.gov, .edu, .mil)
        if clean_domain.endswith(".gov") or clean_domain.endswith(".edu") or clean_domain.endswith(".mil"):
            return {
                "is_qualified": False,
                "reason": "Excluded Top Level Domain (.gov / .edu)",
                "domain": domain,
            }

        # 2. Directory & Aggregator Filter
        if domain in DIRECTORY_DOMAINS or clean_domain in DIRECTORY_DOMAINS:
            return {
                "is_qualified": False,
                "reason": "Directory / Lead Portal Aggregator",
                "domain": domain,
            }

        # 3. Big Tech & Social Platforms Filter
        if domain in BIG_TECH_DOMAINS or clean_domain in BIG_TECH_DOMAINS:
            return {
                "is_qualified": False,
                "reason": "Social Platform / Big Tech Site",
                "domain": domain,
            }

        # 4. News & Media Publishers Filter
        if domain in NEWS_DOMAINS or clean_domain in NEWS_DOMAINS:
            return {
                "is_qualified": False,
                "reason": "News & Media Publisher",
                "domain": domain,
            }

        # 5. National Enterprise & Franchise Chains Filter
        if clean_domain in NATIONAL_ENTERPRISES:
            return {
                "is_qualified": False,
                "reason": "National Franchise / Enterprise Brand",
                "domain": domain,
            }

        # Passed qualification checks: Independent Local SMB
        return {
            "is_qualified": True,
            "reason": "Independent Local SMB Website",
            "domain": domain,
        }
