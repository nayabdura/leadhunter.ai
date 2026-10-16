import re
from typing import Dict, Any


class SEOAnalyzer:
    """Lightweight, ultra-fast SEO evaluator performing essential meta & HTML checks without heavy overhead."""

    @staticmethod
    def analyze_seo(html_content: str, url: str) -> Dict[str, Any]:
        if not html_content:
            return {"seo_score": 0.0, "issues": ["Empty HTML body"]}

        issues = []
        score = 100.0

        # 1. Title Tag Check
        title_match = re.search(r"<title[^>]*>(.*?)</title>", html_content, re.I | re.S)
        title = title_match.group(1).strip() if title_match else ""
        if not title:
            score -= 20.0
            issues.append("Missing <title> tag")
        elif len(title) < 10 or len(title) > 70:
            score -= 5.0
            issues.append("Title length not optimal (recommended: 10-60 chars)")

        # 2. Meta Description Check
        desc_match = re.search(
            r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']',
            html_content,
            re.I,
        )
        desc = desc_match.group(1).strip() if desc_match else ""
        if not desc:
            score -= 20.0
            issues.append("Missing meta description tag")

        # 3. H1 Header Check
        h1_count = len(re.findall(r"<h1[^>]*>.*?</h1>", html_content, re.I | re.S))
        if h1_count == 0:
            score -= 15.0
            issues.append("Missing <h1> primary heading")
        elif h1_count > 1:
            score -= 5.0
            issues.append("Multiple <h1> headings found")

        # 4. Viewport Check (Mobile Responsiveness Tag)
        if "name=\"viewport\"" not in html_content.lower() and "name='viewport'" not in html_content.lower():
            score -= 15.0
            issues.append("Missing mobile viewport meta tag")

        # 5. Favicon Link Check
        if "rel=\"icon\"" not in html_content.lower() and "rel='icon'" not in html_content.lower() and "favicon" not in html_content.lower():
            score -= 5.0
            issues.append("Missing favicon link tag")

        # 6. HTTPS Check
        if not url.startswith("https://"):
            score -= 15.0
            issues.append("Site not secured with HTTPS")

        # 7. OpenGraph Tags
        if "og:title" not in html_content.lower():
            score -= 5.0
            issues.append("Missing OpenGraph social meta tags")

        final_seo_score = max(0.0, min(100.0, round(score, 1)))

        return {
            "seo_score": final_seo_score,
            "title": title,
            "description": desc,
            "has_h1": h1_count > 0,
            "is_https": url.startswith("https://"),
            "issues": issues,
        }
