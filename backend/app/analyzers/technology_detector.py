import re
from typing import Dict, List, Any, Optional

TECH_SIGNATURES = {
    "WordPress": [
        re.compile(r"wp-content", re.I),
        re.compile(r"wp-includes", re.I),
        re.compile(r'<meta[^>]+generator=["\']WordPress', re.I),
    ],
    "Shopify": [
        re.compile(r"cdn\.shopify\.com", re.I),
        re.compile(r"Shopify\.theme", re.I),
    ],
    "Webflow": [
        re.compile(r"uploads-ssl\.webflow\.com", re.I),
        re.compile(r'<html[^>]+data-wf-page', re.I),
    ],
    "Wix": [
        re.compile(r"static\.wixstatic\.com", re.I),
        re.compile(r"wix-code-sdk", re.I),
    ],
    "Squarespace": [
        re.compile(r"static1\.squarespace\.com", re.I),
        re.compile(r"SQUARESPACE_CACHE_VERSION", re.I),
    ],
    "Next.js": [
        re.compile(r"_next/static", re.I),
        re.compile(r"__NEXT_DATA__", re.I),
    ],
    "React": [
        re.compile(r"react-root", re.I),
        re.compile(r"data-reactroot", re.I),
    ],
    "Vue.js": [
        re.compile(r"data-v-[a-f0-9]", re.I),
        re.compile(r"vue\.js", re.I),
    ],
    "Laravel": [
        re.compile(r"X-SRF-TOKEN", re.I),
        re.compile(r"laravel_session", re.I),
    ],
    "PHP": [
        re.compile(r"\.php\b", re.I),
        re.compile(r"PHPSESSID", re.I),
        re.compile(r"X-Powered-By: PHP", re.I),
    ],
    "WooCommerce": [
        re.compile(r"woocommerce", re.I),
    ],
    "Elementor": [
        re.compile(r"elementor", re.I),
    ],
}


class TechnologyDetector:
    """Production technology and CMS detector inspecting scripts, meta tags, and headers."""

    @staticmethod
    def detect_cms_and_tech(html_content: str) -> Dict[str, Any]:
        detected_cms: Optional[str] = None
        detected_techs: List[str] = []

        if not html_content:
            return {"cms": "Custom / Unknown", "technologies": []}

        for tech, patterns in TECH_SIGNATURES.items():
            for pattern in patterns:
                if pattern.search(html_content):
                    if tech in ["WordPress", "Shopify", "Webflow", "Wix", "Squarespace", "Next.js", "Laravel", "PHP"]:
                        if not detected_cms:
                            detected_cms = tech
                    if tech not in detected_techs:
                        detected_techs.append(tech)
                    break

        return {
            "cms": detected_cms or "Custom / Generic",
            "technologies": detected_techs,
        }
