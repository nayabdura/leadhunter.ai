import re
from typing import Dict, Any
from urllib.parse import urlparse

# Strict List of Non-Client Directories, Aggregators, Portals & Social Platforms
EXCLUDED_NON_CLIENT_DOMAINS = {
    # Directory & Lead Portals
    "yelp.com", "angi.com", "bbb.org", "thumbtack.com", "homeadvisor.com",
    "yellowpages.com", "superpages.com", "mapquest.com", "houzz.com", "porch.com",
    "bark.com", "buildzoom.com", "nextdoor.com", "networx.com", "manta.com",
    "citysearch.com", "dexknows.com", "chamberofcommerce.com", "dnb.com", "zoominfo.com",
    "whitepages.com", "buzzfile.com", "foursquare.com", "merchantcircle.com",
    "ezlocal.com", "spoke.com", "cylex.us.com", "brownbook.net", "hotfrog.com",

    # Healthcare / Medical Aggregators & Portals
    "zocdoc.com", "healthgrades.com", "vitals.com", "webmd.com", "doximity.com",
    "sharecare.com", "findatopdoc.com", "castleconnolly.com", "1800dentist.com",
    "opencare.com", "carecredit.com", "goodrx.com",

    # Legal Aggregators & Directories
    "avvo.com", "findlaw.com", "justia.com", "lawyers.com", "martindale.com", "nolo.com",

    # Real Estate & Automotive Aggregators
    "zillow.com", "trulia.com", "realtor.com", "redfin.com", "apartments.com",
    "cars.com", "autotrader.com", "carfax.com", "edmunds.com", "cargurus.com",

    # Restaurant & Booking Aggregators
    "opentable.com", "resy.com", "tripadvisor.com", "grubhub.com", "doordash.com", "ubereats.com",

    # B2B & Software Portals
    "clutch.co", "upcity.com", "goodfirms.co", "g2.com", "capterra.com", "trustpilot.com",
    "sitejabber.com", "crunchbase.com", "pitchbook.com",

    # Job Boards & Staffing Portals
    "glassdoor.com", "indeed.com", "ziprecruiter.com", "monster.com", "careerbuilder.com",
    "simplyhired.com", "snagajob.com", "jooble.org",

    # Big Tech & Social Platforms
    "facebook.com", "instagram.com", "twitter.com", "x.com", "linkedin.com",
    "youtube.com", "tiktok.com", "pinterest.com", "reddit.com", "wikipedia.org",
    "google.com", "bing.com", "duckduckgo.com", "yahoo.com", "amazon.com", "apple.com",

    # News & Media Publishers
    "nytimes.com", "cnn.com", "forbes.com", "bloomberg.com", "washingtonpost.com",
    "wsj.com", "huffpost.com", "reuters.com", "usatoday.com", "businessinsider.com",
    "chron.com", "usnews.com", "nbcnews.com", "cbsnews.com", "foxnews.com"
}


class URLFilter:
    """Production URL Filter ensuring only genuine prospective client business websites
    are crawled, automatically rejecting directory aggregators, portal listings,
    social media pages, and non-business domains.
    """

    @classmethod
    def extract_base_domain(cls, domain: str) -> str:
        """Extract apex/base domain (e.g. www.zocdoc.com -> zocdoc.com, sub.domain.co.uk)."""
        d = domain.lower().strip()
        if d.startswith("www."):
            d = d[4:]
        parts = d.split(".")
        if len(parts) > 2 and parts[-2] in ["co", "com", "org", "net", "gov", "edu"]:
            return ".".join(parts[-3:])
        elif len(parts) > 2:
            return ".".join(parts[-2:])
        return d

    @classmethod
    def evaluate_url(cls, url: str) -> Dict[str, Any]:
        if not url:
            return {"is_acceptable": False, "reason": "Empty URL", "domain": ""}

        parsed = urlparse(url if "://" in url else f"http://{url}")
        domain = parsed.netloc.lower()
        if not domain:
            domain = url.split("/")[0].lower()

        base_domain = cls.extract_base_domain(domain)

        # 1. Government & Educational TLDs
        if base_domain.endswith(".gov") or base_domain.endswith(".edu") or base_domain.endswith(".mil"):
            return {
                "is_acceptable": False,
                "reason": "Excluded Top Level Domain (.gov / .edu / .mil)",
                "domain": domain,
            }

        # 2. Non-Client Directories, Aggregators, Portals & Social Media
        if base_domain in EXCLUDED_NON_CLIENT_DOMAINS:
            return {
                "is_acceptable": False,
                "reason": f"Excluded Directory / Aggregator / Portal ({base_domain})",
                "domain": domain,
            }

        # 3. Accept all direct business websites
        return {
            "is_acceptable": True,
            "reason": "Accepted Business Website",
            "domain": domain,
        }
