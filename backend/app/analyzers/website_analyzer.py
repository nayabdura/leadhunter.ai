import re
from typing import Dict, Any
from app.analyzers.technology_detector import TechnologyDetector
from app.analyzers.performance import PerformanceAnalyzer


class WebsiteAnalyzer:
    """Combines technology detection, meta tag evaluation, and heuristics to produce

    website and lead quality scores.
    """

    @staticmethod
    def analyze_site(html_content: str, url: str, load_time_ms: float = 0.0) -> Dict[str, Any]:
        if not html_content:
            return {
                "title": None,
                "description": None,
                "cms": "Unknown",
                "website_score": 0.0,
                "lead_score": 0.0,
            }

        # 1. Title Extraction
        title_match = re.search(r"<title[^>]*>(.*?)</title>", html_content, re.IGNORECASE | re.DOTALL)
        title = title_match.group(1).strip() if title_match else None

        # 2. Meta Description
        desc_match = re.search(
            r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']',
            html_content,
            re.IGNORECASE,
        )
        description = desc_match.group(1).strip() if desc_match else None

        # 3. CMS & Tech
        tech_data = TechnologyDetector.detect_cms_and_tech(html_content)
        cms = tech_data["cms"]

        # 4. Performance
        perf = PerformanceAnalyzer.analyze_performance(html_content, load_time_ms)

        # 5. Score Calculation (0.0 to 100.0)
        website_score = 50.0  # Base
        if title:
            website_score += 15.0
        if description:
            website_score += 15.0
        if url.startswith("https://"):
            website_score += 10.0
        if perf["content_size_kb"] > 10.0:
            website_score += 10.0

        website_score = min(100.0, website_score)

        # Lead score: higher if site has indicators needing modernization or good business match
        lead_score = round((website_score * 0.7) + (25.0 if cms != "WordPress" else 15.0), 1)

        return {
            "title": title,
            "description": description,
            "cms": cms,
            "technologies": tech_data["technologies"],
            "performance": perf,
            "website_score": round(website_score, 1),
            "lead_score": min(100.0, lead_score),
        }
