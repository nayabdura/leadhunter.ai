import time
from typing import Dict, Any


class PerformanceAnalyzer:
    """Measures load times, HTML payload sizes, and DOM node density."""

    @staticmethod
    def analyze_performance(html_content: str, load_time_ms: float = 0.0) -> Dict[str, Any]:
        content_length_kb = round(len(html_content.encode("utf-8")) / 1024, 2) if html_content else 0.0
        script_count = html_content.count("<script") if html_content else 0
        img_count = html_content.count("<img") if html_content else 0

        return {
            "load_time_ms": round(load_time_ms, 2),
            "content_size_kb": content_length_kb,
            "script_tag_count": script_count,
            "image_tag_count": img_count,
        }
