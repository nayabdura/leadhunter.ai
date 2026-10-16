import re
from typing import Dict, Any

CONFIDENCE_MAP = {
    "owner": 95.0,
    "founder": 95.0,
    "ceo": 95.0,
    "president": 95.0,
    "sales": 90.0,
    "contact": 85.0,
    "hello": 85.0,
    "info": 80.0,
    "office": 80.0,
    "support": 70.0,
    "admin": 60.0,
}

ROLE_KEYWORDS = {
    "Owner": [r"owner", r"proprietor"],
    "Founder": [r"founder", r"co-founder"],
    "CEO": [r"ceo", r"chief executive officer"],
    "President": [r"president"],
    "Director": [r"director", r"managing director"],
    "Manager": [r"manager", r"general manager"],
}


class EmailConfidenceExtractor:
    """Calculates email confidence score based on prefix prefix authority

    and detects associated contact roles (Owner, CEO, Founder, Manager, etc.).
    """

    @staticmethod
    def evaluate_email_and_role(email: str, html_content: str = "") -> Dict[str, Any]:
        if not email:
            return {"confidence_score": 0.0, "contact_role": "Unknown"}

        prefix = email.split("@")[0].lower()

        # Calculate Email Confidence Score
        confidence = 80.0  # Default baseline for personal named emails (e.g., john@domain.com)
        for key, score in CONFIDENCE_MAP.items():
            if prefix.startswith(key):
                confidence = score
                break

        # Detect Contact Role
        detected_role = "Unknown"
        text_corpus = f"{prefix} {html_content[:3000]}".lower()

        for role, keywords in ROLE_KEYWORDS.items():
            if any(re.search(kw, text_corpus, re.I) for kw in keywords):
                detected_role = role
                break

        return {
            "confidence_score": confidence,
            "contact_role": detected_role,
        }
