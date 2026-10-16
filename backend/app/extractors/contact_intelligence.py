import re
import socket
from typing import Dict, Any, List, Optional, Set
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from app.extractors.email_extractor import EmailExtractor

COMMON_MAILBOX_PREFIXES = [
    "info", "contact", "hello", "hi", "office", "sales", "support",
    "team", "service", "customerservice", "appointments", "booking",
    "owner", "founder", "ceo", "director", "manager", "operations",
    "admin", "billing", "accounts", "marketing"
]

NAME_STOPWORDS = {
    "helvetica", "noto", "roboto", "sans", "serif", "arial", "poppins", "montserrat",
    "lato", "inter", "segoe", "georgia", "verdana", "cookies", "consent", "privacy",
    "policy", "terms", "service", "conditions", "copyright", "rights", "reserved",
    "loading", "menu", "close", "open", "read", "more", "learn", "click", "here",
    "submit", "sign", "in", "up", "search", "navigation", "header", "footer",
    "toggle", "dropdown", "button", "modal", "overlay", "wrapper", "container"
}

NAME_REGEX = re.compile(r"\b([A-Z][a-z]{2,15})\s+([A-Z][a-z]{2,15})\b")


class ContactIntelligenceEngine:
    """Production-grade Contact Intelligence & Multi-Email Discovery Engine.
    Prioritizes domain-matching emails, classifies departments, decodes obfuscated contacts,
    and cleanly filters out web/CSS artifacts.
    """

    @staticmethod
    def check_mx_record(domain: str) -> bool:
        """Perform real DNS MX record resolution using EmailValidator."""
        if not domain:
            return False
        from app.validators.email_validator import EmailValidator
        return EmailValidator.check_mx_record(domain).get("has_mx", False)

    @classmethod
    def rank_emails(cls, email_set: Set[str], domain: str = "") -> List[str]:
        """Rank collected emails with strict domain-matching priority:
        1. Domain Executive / Owner / Doctor / Founder
        2. Domain Personal Named Emails (e.g. john.smith@company.com)
        3. Domain Sales / Quotes / Inquiries
        4. Domain Office / Contact / Hello / Info
        5. Domain Support / Service
        6. Domain Admin / Billing / Operations
        7. Other Domain Emails
        8. Free Webmail (Gmail/Yahoo) used as official contact
        9. External Agency / Dev / Third-Party Emails
        """
        clean_domain = domain.lower().replace("www.", "").strip()

        def get_rank(email: str) -> tuple:
            parts = email.split("@")
            if len(parts) != 2:
                return (99, email)
            prefix, email_domain = parts[0].lower(), parts[1].lower()

            is_own_domain = bool(clean_domain and (email_domain == clean_domain or email_domain.endswith(f".{clean_domain}")))
            is_free_webmail = any(fw in email_domain for fw in ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "aol.com"])

            # 1. Executive / Leadership on target domain
            if is_own_domain and any(k in prefix for k in ["owner", "founder", "ceo", "director", "president", "principal", "doctor", "dr.", "dr"]):
                return (1, email)

            # 2. Personal named email on target domain (e.g. contains a dot or single first name)
            if is_own_domain and ("." in prefix or "_" in prefix) and not any(k in prefix for k in COMMON_MAILBOX_PREFIXES):
                return (2, email)

            # 3. Sales / New Business / Quotes on target domain
            if is_own_domain and any(k in prefix for k in ["sales", "quote", "estimate", "newbusiness", "inquiry", "inquiries"]):
                return (3, email)

            # 4. Office / Front Desk / Hello / Info on target domain
            if is_own_domain and any(k in prefix for k in ["office", "hello", "contact", "info", "hi", "appointments", "booking", "team"]):
                return (4, email)

            # 5. Support / Service on target domain
            if is_own_domain and any(k in prefix for k in ["support", "service", "help", "care", "customerservice"]):
                return (5, email)

            # 6. Admin / Billing / Operations on target domain
            if is_own_domain and any(k in prefix for k in ["admin", "billing", "accounts", "operations", "finance", "legal"]):
                return (6, email)

            # 7. Other email on target domain
            if is_own_domain:
                return (7, email)

            # 8. Free webmail contact
            if is_free_webmail:
                return (8, email)

            # 9. External third-party / agency email (e.g. drivestl.com, wix.com, etc.)
            return (9, email)

        sorted_emails = sorted(list(email_set), key=get_rank)
        return sorted_emails

    @classmethod
    def categorize_emails(cls, emails: List[str], domain: str = "") -> Dict[str, List[str]]:
        """Categorize multiple discovered emails into functional business roles."""
        categories: Dict[str, List[str]] = {
            "Executive & Leadership": [],
            "Direct & Personal": [],
            "Sales & Quotes": [],
            "Office & Front Desk": [],
            "Support & Inquiries": [],
            "Billing & Operations": [],
            "External & Partners": []
        }
        clean_domain = domain.lower().replace("www.", "").strip()

        for email in emails:
            parts = email.split("@")
            if len(parts) != 2:
                continue
            prefix, email_domain = parts[0].lower(), parts[1].lower()
            is_own_domain = bool(clean_domain and (email_domain == clean_domain or email_domain.endswith(f".{clean_domain}")))

            if not is_own_domain and not any(fw in email_domain for fw in ["gmail.com", "yahoo.com", "outlook.com"]):
                categories["External & Partners"].append(email)
            elif any(k in prefix for k in ["owner", "founder", "ceo", "director", "president", "doctor", "dr"]):
                categories["Executive & Leadership"].append(email)
            elif any(k in prefix for k in ["sales", "quote", "estimate", "inquiries"]):
                categories["Sales & Quotes"].append(email)
            elif any(k in prefix for k in ["office", "appointments", "booking"]):
                categories["Office & Front Desk"].append(email)
            elif any(k in prefix for k in ["support", "service", "help", "care", "info", "contact", "hello", "hi"]):
                categories["Support & Inquiries"].append(email)
            elif any(k in prefix for k in ["admin", "billing", "accounts", "operations"]):
                categories["Billing & Operations"].append(email)
            else:
                categories["Direct & Personal"].append(email)

        # Remove empty categories
        return {k: v for k, v in categories.items() if v}

    @classmethod
    def extract_clean_names(cls, html_content: str) -> List[tuple]:
        """Extract genuine human person names, scrubbing CSS fonts, scripts, and UI stopwords."""
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            # Remove scripts, styles, svg, and form buttons
            for tag in soup(["script", "style", "svg", "noscript", "nav", "footer", "button"]):
                tag.decompose()
            clean_text = soup.get_text(separator=" ")
        except Exception:
            clean_text = re.sub(r"<[^>]+>", " ", html_content)

        found_names: List[tuple] = []
        matches = NAME_REGEX.findall(clean_text[:5000])

        for first, last in matches:
            f_low, l_low = first.lower(), last.lower()
            if f_low in NAME_STOPWORDS or l_low in NAME_STOPWORDS:
                continue
            if len(first) < 3 or len(last) < 3:
                continue
            if (first, last) not in found_names:
                found_names.append((first, last))

        return found_names

    @classmethod
    def process_website_contact_intelligence(
        cls,
        website_url: str,
        combined_html_contents: List[str],
        schema_email: Optional[str] = None,
    ) -> Dict[str, Any]:
        parsed = urlparse(website_url)
        domain = parsed.netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]

        # 1. Collect EVERY email across ALL crawled internal pages into a Python set()
        raw_email_set: Set[str] = set()

        full_concatenated_html = " ".join(combined_html_contents)
        extracted = EmailExtractor.extract_emails(full_concatenated_html)
        for e in extracted:
            raw_email_set.add(e.lower())

        if schema_email:
            raw_email_set.add(schema_email.lower())

        # Multi-Channel Contact Method Discovery across all crawled HTML
        low_html = full_concatenated_html.lower()
        has_contact_form = "<form" in low_html or 'input type="submit"' in low_html
        has_whatsapp = any(w in low_html for w in ["wa.me/", "api.whatsapp.com", "whatsapp://"])
        has_telegram = "t.me/" in low_html or "telegram.me/" in low_html
        has_google_maps = any(g in low_html for g in ["google.com/maps", "maps.google.com", "g.page"])
        has_booking = any(b in low_html for b in ["calendly.com", "acuityscheduling.com", "booksy.com", "appointlet.com"])
        has_live_chat = any(c in low_html for c in ["tidio.co", "intercom.io", "crisp.chat", "tawk.to", "livechat", "zendesk"])

        contact_methods: List[str] = []
        if raw_email_set:
            contact_methods.append("Email")
        if has_contact_form:
            contact_methods.append("Contact Form")
        if has_whatsapp:
            contact_methods.append("WhatsApp")
        if has_telegram:
            contact_methods.append("Telegram")
        if has_booking:
            contact_methods.append("Booking System")
        if has_live_chat:
            contact_methods.append("Live Chat")
        if has_google_maps:
            contact_methods.append("Google Maps")

        # Local DNS MX Check
        mx_exists = cls.check_mx_record(domain)

        all_found_emails: List[str] = []
        secondary_emails: List[str] = []
        generated_emails: List[str] = []
        department_emails: Dict[str, List[str]] = {}
        primary_email = None
        email_source = "NONE"
        email_confidence = 0.0

        # IF VERIFIED EMAILS EXIST (NEVER STOP EARLY, PROCESS AND RANK ENTIRE SET)
        if raw_email_set:
            ranked_list = cls.rank_emails(raw_email_set, domain=domain)
            primary_email = ranked_list[0]
            all_found_emails = ranked_list
            secondary_emails = ranked_list[1:]
            department_emails = cls.categorize_emails(ranked_list, domain=domain)
            email_source = "FOUND"

            # Check if primary email matches company domain
            primary_domain = primary_email.split("@")[1].lower() if "@" in primary_email else ""
            matches_own_domain = bool(domain and (primary_domain == domain or primary_domain.endswith(f".{domain}")))

            if matches_own_domain:
                email_confidence = 100.0 if mx_exists else 90.0
            else:
                email_confidence = 80.0 if mx_exists else 70.0
        else:
            # ZERO EMAILS EXIST: ONLY THEN GENERATE MAILBOX PATTERNS & NAMES
            if domain:
                for prefix in COMMON_MAILBOX_PREFIXES:
                    gen_e = f"{prefix}@{domain}"
                    if gen_e not in generated_emails:
                        generated_emails.append(gen_e)

                # Extract verified clean names (no font or UI keywords)
                clean_names = cls.extract_clean_names(full_concatenated_html)
                for first, last in clean_names[:2]:
                    f_low, l_low = first.lower(), last.lower()
                    patterns = [
                        f"{f_low}@{domain}",
                        f"{f_low}.{l_low}@{domain}",
                        f"{f_low}{l_low}@{domain}",
                        f"{f_low[0]}.{l_low}@{domain}",
                    ]
                    for p in patterns:
                        if p not in generated_emails:
                            generated_emails.append(p)

            primary_email = generated_emails[0] if generated_emails else None
            if primary_email:
                email_source = "GENERATED"
                email_confidence = 60.0 if mx_exists else 40.0

        # Calculate Contact Opportunity Score
        contact_opportunity_score = 0.0
        if email_source == "FOUND":
            contact_opportunity_score += 40.0
            # Extra points if multiple emails discovered
            if len(all_found_emails) > 1:
                contact_opportunity_score += 15.0
            prefix = primary_email.split("@")[0].lower() if primary_email else ""
            if any(k in prefix for k in ["owner", "ceo", "founder", "president", "doctor", "dr"]):
                contact_opportunity_score += 15.0
        elif email_source == "GENERATED":
            contact_opportunity_score += 15.0

        if has_whatsapp:
            contact_opportunity_score += 15.0
        if has_contact_form:
            contact_opportunity_score += 10.0
        if has_booking:
            contact_opportunity_score += 5.0

        return {
            "primary_email": primary_email,
            "all_found_emails": all_found_emails,
            "secondary_emails": secondary_emails,
            "department_emails": department_emails,
            "generated_emails": generated_emails,
            "email_source": email_source,
            "email_confidence": email_confidence,
            "mx_record_exists": mx_exists,
            "contact_form": has_contact_form,
            "whatsapp": has_whatsapp,
            "telegram": has_telegram,
            "google_maps": has_google_maps,
            "booking_system": has_booking,
            "live_chat": has_live_chat,
            "contact_methods": contact_methods,
            "contact_opportunity_score": min(100.0, contact_opportunity_score),
        }
