import json
import re
from typing import Dict, Any, Optional


class SchemaParser:
    """Parser for JSON-LD structured data and meta metadata embedded in HTML."""

    @staticmethod
    def parse_json_ld(html_content: str) -> Dict[str, Any]:
        """Extract JSON-LD scripts (Organization, LocalBusiness) from HTML."""
        results: Dict[str, Any] = {
            "name": None,
            "email": None,
            "telephone": None,
            "address": None,
            "sameAs": [],
        }

        if not html_content:
            return results

        json_ld_matches = re.findall(
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            html_content,
            re.DOTALL | re.IGNORECASE,
        )

        for script in json_ld_matches:
            try:
                data = json.loads(script.strip())
                if isinstance(data, list):
                    items = data
                else:
                    items = [data]

                for item in items:
                    item_type = item.get("@type", "")
                    if any(
                        t in str(item_type)
                        for t in ["Organization", "LocalBusiness", "Corporation"]
                    ):
                        results["name"] = results["name"] or item.get("name")
                        results["email"] = results["email"] or item.get("email")
                        results["telephone"] = results["telephone"] or item.get(
                            "telephone"
                        )
                        results["address"] = results["address"] or item.get("address")
                        same_as = item.get("sameAs", [])
                        if isinstance(same_as, list):
                            results["sameAs"].extend(same_as)
                        elif isinstance(same_as, str):
                            results["sameAs"].append(same_as)
            except Exception:
                continue

        return results
