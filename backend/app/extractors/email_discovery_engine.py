import re
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse
from app.extractors.email_extractor import EmailExtractor
from app.extractors.contact_intelligence import ContactIntelligenceEngine, COMMON_MAILBOX_PREFIXES


class EmailDiscoveryEngine:
    """5-Stage Email Discovery & Multi-Email Intelligence Engine maximizing verified
    email recovery, ranking all found emails, and cleanly segregating pattern estimates.
    """

    @staticmethod
    def discover_and_generate_emails(
        website_url: str, html_content: str = "", schema_email: Optional[str] = None
    ) -> Dict[str, Any]:
        parsed = urlparse(website_url)
        domain = parsed.netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]

        # STAGE 1 & 2: Direct Website & Mailto Extraction
        extracted_emails = EmailExtractor.extract_emails(html_content)

        found_email_set = set(extracted_emails)
        if schema_email:
            found_email_set.add(schema_email.lower())

        # If verified emails were found on the site
        if found_email_set:
            ranked_list = ContactIntelligenceEngine.rank_emails(found_email_set, domain=domain)
            primary = ranked_list[0]
            secondary = ranked_list[1:]
            dept_map = ContactIntelligenceEngine.categorize_emails(ranked_list, domain=domain)

            primary_domain = primary.split("@")[1].lower() if "@" in primary else ""
            is_own_domain = bool(domain and (primary_domain == domain or primary_domain.endswith(f".{domain}")))
            confidence = 100.0 if is_own_domain else 85.0

            return {
                "primary_email": primary,
                "all_found_emails": ranked_list,
                "secondary_emails": secondary,
                "department_emails": dept_map,
                "generated_emails": [],
                "email_source": "FOUND",
                "email_confidence": confidence,
            }

        # STAGE 3 & 4: Fallback Email Pattern Generation (Only when 0 verified emails exist)
        generated_list: List[str] = []

        if domain:
            # Stage 3: Common Mailbox Domain Patterns
            for prefix in COMMON_MAILBOX_PREFIXES:
                gen_email = f"{prefix}@{domain}"
                if gen_email not in generated_list:
                    generated_list.append(gen_email)

            # Stage 4: Person Name Email Patterns (if genuine names detected)
            clean_names = ContactIntelligenceEngine.extract_clean_names(html_content)
            for first, last in clean_names[:2]:
                f_low = first.lower()
                l_low = last.lower()

                patterns = [
                    f"{f_low}@{domain}",
                    f"{f_low}.{l_low}@{domain}",
                    f"{f_low}{l_low}@{domain}",
                    f"{f_low[0]}.{l_low}@{domain}",
                ]
                for p in patterns:
                    if p not in generated_list:
                        generated_list.append(p)

        primary_generated = generated_list[0] if generated_list else None

        return {
            "primary_email": primary_generated,
            "all_found_emails": [],
            "secondary_emails": [],
            "department_emails": {},
            "generated_emails": generated_list,
            "email_source": "GENERATED" if primary_generated else "NONE",
            "email_confidence": 60.0 if primary_generated else 0.0,
        }
