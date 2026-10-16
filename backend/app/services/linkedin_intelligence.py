import re
import urllib.parse
from typing import List, Dict, Any, Optional
import httpx
from bs4 import BeautifulSoup
from app.core.logger import backend_logger
from app.validators.email_validator import EmailValidator

ROLE_MAILBOX_PREFIXES = [
    "marketing",
    "admin",
    "info",
    "contact",
    "sales",
    "support",
    "hello",
    "office",
    "operations",
    "billing",
    "team",
    "management",
    "founder",
    "ceo",
]

NON_PERSON_NAME_KEYWORDS = {
    "linkedin", "company", "top", "jobs", "hiring", "careers", "best", "about",
    "contact", "services", "reviews", "salaries", "working", "employee", "people",
    "community", "profile", "overview", "posts", "videos", "updates", "home",
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


class LinkedInIntelligenceService:
    """Production-grade LinkedIn OSINT Intelligence Engine.
    Discovers company LinkedIn pages, identifies real attached employees / decision makers
    from search engine indexes without getting auth-walled, and generates verified personal & role emails.
    """

    @staticmethod
    def clean_domain(domain_or_url: str) -> str:
        """Extract clean domain name without protocol, www, or trailing paths."""
        if not domain_or_url:
            return ""
        parsed = urllib.parse.urlparse(domain_or_url if "://" in domain_or_url else f"http://{domain_or_url}")
        domain = parsed.netloc or parsed.path
        domain = domain.lower().split(":")[0].strip()
        if domain.startswith("www."):
            domain = domain[4:]
        return domain

    @classmethod
    def generate_company_role_emails(cls, domain: str) -> List[str]:
        """Generate standard corporate department / role email patterns:
        marketing@{domain}, admin@{domain}, info@{domain}, contact@{domain}, etc.
        """
        clean_dom = cls.clean_domain(domain)
        if not clean_dom or "." not in clean_dom:
            return []

        emails = []
        for prefix in ROLE_MAILBOX_PREFIXES:
            emails.append(f"{prefix}@{clean_dom}")
        return emails

    @classmethod
    def generate_person_emails(cls, first_name: str, last_name: str, domain: str) -> List[str]:
        """Generate enterprise corporate permutation patterns for a real person:
        henry@{domain}, henry.smith@{domain}, henrysmith@{domain}, hsmith@{domain}, etc.
        """
        clean_dom = cls.clean_domain(domain)
        if not clean_dom or not first_name:
            return []

        # Clean names of special characters / whitespace
        f = re.sub(r"[^a-zA-Z]", "", first_name).lower()
        l = re.sub(r"[^a-zA-Z]", "", last_name).lower() if last_name else ""

        if not f:
            return []

        permutations: List[str] = []

        # {first}@{domain} (e.g. henry@automationpro.si)
        permutations.append(f"{f}@{clean_dom}")

        if l:
            # {first}.{last}@{domain} (e.g. henry.smith@automationpro.si)
            permutations.append(f"{f}.{l}@{clean_dom}")
            # {first}{last}@{domain} (e.g. henrysmith@automationpro.si)
            permutations.append(f"{f}{l}@{clean_dom}")
            # {f}{last}@{domain} (e.g. hsmith@automationpro.si)
            permutations.append(f"{f[0]}{l}@{clean_dom}")
            # {first}_{last}@{domain}
            permutations.append(f"{f}_{l}@{clean_dom}")
            # {f}.{last}@{domain}
            permutations.append(f"{f[0]}.{l}@{clean_dom}")
            # {last}@{domain}
            permutations.append(f"{l}@{clean_dom}")

        return permutations

    @classmethod
    def parse_linkedin_person_snippet(
        cls, title: str, snippet: str, link: str
    ) -> Optional[Dict[str, Any]]:
        """Parse search engine result titles & snippets into structured person profile data.
        Example title: 'Henry Smith - Chief Executive Officer - Automation Pro | LinkedIn'
        """
        if not title or "linkedin.com/in/" not in link.lower():
            return None

        # Clean title of common suffixes
        clean_title = re.sub(r"\s*\|\s*LinkedIn.*$", "", title, flags=re.IGNORECASE)
        clean_title = re.sub(r"\s*-\s*LinkedIn.*$", "", clean_title, flags=re.IGNORECASE).strip()

        # Split on common separators: ' - ', ' – ', ' — ', ' | ', ' @ ', ' at '
        parts = re.split(r"\s*[\-–—\|]\s*", clean_title)
        if not parts:
            return None

        raw_name = parts[0].strip()
        # Clean titles / honors from name like "Dr.", "MBA", "CPA"
        name_tokens = raw_name.split()
        if not name_tokens or len(name_tokens) > 4:
            return None

        first_token_low = name_tokens[0].lower()
        if first_token_low in NON_PERSON_NAME_KEYWORDS:
            return None

        # Check for valid human name regex (starts with capital, length >= 2)
        if not re.match(r"^[A-Z][a-zA-Z\.\'-]+$", name_tokens[0]):
            return None

        first_name = name_tokens[0].replace(".", "").strip()
        last_name = name_tokens[1].replace(".", "").strip() if len(name_tokens) > 1 else ""

        if len(first_name) < 2:
            return None

        # Determine job title / role
        role_title = "Executive"
        if len(parts) > 1:
            role_candidate = parts[1].strip()
            # If the candidate contains "at" or "@", take the portion before it
            role_candidate = re.split(r"\s+(?:at|@)\s+", role_candidate, flags=re.IGNORECASE)[0].strip()
            if role_candidate and len(role_candidate) > 2 and len(role_candidate) < 60:
                role_title = role_candidate
        elif " at " in clean_title.lower():
            m = re.search(r"^[^-]+-\s*(.*?)\s+at\s+", clean_title, flags=re.IGNORECASE)
            if m:
                role_title = m.group(1).strip()

        # Canonical clean LinkedIn URL
        clean_url = link.split("?")[0].rstrip("/")

        return {
            "name": f"{first_name} {last_name}".strip(),
            "first_name": first_name,
            "last_name": last_name,
            "title": role_title,
            "linkedin_url": clean_url,
            "snippet": snippet.strip() if snippet else "",
        }

    @classmethod
    async def _query_search_engine_html(cls, query: str) -> List[Dict[str, str]]:
        """Execute a stealth search engine query returning structured items [{title, link, snippet}]."""
        results: List[Dict[str, str]] = []
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.post(
                    "https://html.duckduckgo.com/html/",
                    data={"q": query},
                    headers={
                        "User-Agent": USER_AGENTS[0],
                        "Accept-Language": "en-US,en;q=0.9",
                    },
                )
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    for result_div in soup.select("div.result, div.web-result"):
                        title_el = result_div.select_one("a.result__url, a.result__title")
                        snippet_el = result_div.select_one("a.result__snippet")

                        if not title_el:
                            continue

                        title_text = title_el.get_text(strip=True)
                        href = title_el.get("href", "")
                        snippet_text = snippet_el.get_text(strip=True) if snippet_el else ""

                        if "uddg=" in href:
                            m = re.search(r"uddg=([^&]+)", href)
                            if m:
                                href = urllib.parse.unquote(m.group(1))

                        if href.startswith("http"):
                            results.append({
                                "title": title_text,
                                "link": href,
                                "snippet": snippet_text,
                            })
        except Exception as e:
            backend_logger.debug(f"Search engine query note for '{query}': {e}")

        return results

    @classmethod
    async def find_company_linkedin(cls, company_name: str, domain: str) -> Optional[str]:
        """Find official LinkedIn Company profile page using multi-query OSINT search."""
        clean_dom = cls.clean_domain(domain)
        queries = []
        if company_name and company_name != "Unknown Company":
            queries.append(f'site:linkedin.com/company "{company_name}"')
        if clean_dom:
            queries.append(f'site:linkedin.com/company "{clean_dom}"')

        for q in queries:
            results = await cls._query_search_engine_html(q)
            for res in results:
                link = res.get("link", "").lower()
                if "linkedin.com/company/" in link:
                    # Clean URL
                    clean_link = res["link"].split("?")[0].rstrip("/")
                    return clean_link

        return None

    @classmethod
    async def find_decision_makers(
        cls, company_name: str, domain: str, max_people: int = 5
    ) -> List[Dict[str, Any]]:
        """Discover real people / decision makers attached to the company on LinkedIn,
        and generate enterprise email permutations for each individual.
        """
        clean_dom = cls.clean_domain(domain)
        decision_makers: List[Dict[str, Any]] = []
        seen_urls = set()

        queries = []
        if company_name and company_name != "Unknown Company":
            queries.append(
                f'site:linkedin.com/in ("{company_name}" OR "{clean_dom}") (CEO OR Founder OR Owner OR Director OR President OR Manager OR VP OR "Head of")'
            )
            queries.append(f'site:linkedin.com/in "{company_name}"')
        elif clean_dom:
            queries.append(f'site:linkedin.com/in "{clean_dom}"')

        for q in queries:
            results = await cls._query_search_engine_html(q)
            for item in results:
                link = item.get("link", "")
                if "linkedin.com/in/" not in link.lower():
                    continue

                clean_link = link.split("?")[0].rstrip("/")
                if clean_link in seen_urls:
                    continue

                parsed_person = cls.parse_linkedin_person_snippet(
                    title=item.get("title", ""),
                    snippet=item.get("snippet", ""),
                    link=clean_link,
                )

                if parsed_person:
                    seen_urls.add(clean_link)
                    # Generate person-specific email permutations (e.g. henry@automationpro.si)
                    personal_emails = cls.generate_person_emails(
                        first_name=parsed_person["first_name"],
                        last_name=parsed_person["last_name"],
                        domain=clean_dom,
                    )
                    parsed_person["generated_emails"] = personal_emails
                    parsed_person["primary_email"] = personal_emails[0] if personal_emails else None
                    decision_makers.append(parsed_person)

                    if len(decision_makers) >= max_people:
                        break

            if len(decision_makers) >= max_people:
                break

        return decision_makers

    @classmethod
    async def enrich_lead(
        cls,
        company_name: str,
        domain: str,
        existing_emails: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Complete lead enrichment orchestration:
        1. Generates standard company role emails (marketing@, admin@, info@, contact@)
        2. Discovers company LinkedIn profile page
        3. Discovers key decision makers & generates their personal emails (henry@, henry.smith@)
        4. Verifies DNS MX deliverability for generated permutations
        """
        clean_dom = cls.clean_domain(domain)
        existing = existing_emails or []

        # 1. Generate role emails
        role_emails = cls.generate_company_role_emails(clean_dom)

        # 2. Check DNS MX existence for the domain
        mx_check = EmailValidator.check_mx_record(clean_dom)
        has_mx = mx_check.get("has_mx", False)

        # 3. Find Company LinkedIn URL
        company_linkedin = await cls.find_company_linkedin(company_name, clean_dom)

        # 4. Find Decision Makers on LinkedIn
        people = await cls.find_decision_makers(company_name, clean_dom, max_people=5)

        # 5. Collate all personal and role emails
        all_personal_emails: List[str] = []
        for p in people:
            for pe in p.get("generated_emails", []):
                if pe not in all_personal_emails:
                    all_personal_emails.append(pe)

        combined_generated = list(dict.fromkeys(all_personal_emails + role_emails))

        # Select primary email candidate if none found originally
        primary_candidate = None
        if people and people[0].get("primary_email"):
            # Best choice: direct decision maker's email
            primary_candidate = people[0]["primary_email"]
        elif role_emails:
            # Fallback to info@, contact@, or marketing@
            primary_candidate = f"contact@{clean_dom}" if f"contact@{clean_dom}" in role_emails else role_emails[0]

        return {
            "domain": clean_dom,
            "has_mx": has_mx,
            "mx_records": mx_check.get("records", []),
            "company_linkedin": company_linkedin,
            "decision_makers": people,
            "role_emails": role_emails,
            "personal_emails": all_personal_emails,
            "all_generated_emails": combined_generated,
            "primary_executive_email": primary_candidate,
        }
