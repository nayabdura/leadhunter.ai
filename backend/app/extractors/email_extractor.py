import re
import html
import urllib.parse
from typing import List, Set

EMAIL_REGEX = re.compile(
    r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b", re.IGNORECASE
)

# Common asset and code file extensions that cause false email matches (e.g. image@2x.png)
EXCLUDED_EXTENSIONS = (
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js",
    ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mp3", ".webm", ".ico", ".pdf"
)

# Dummy, mock, framework, and tracking domains that should never be saved as business leads
JUNK_DOMAINS = {
    "example.com", "example.org", "domain.com", "yourdomain.com", "yoursite.com",
    "yourcompany.com", "email.com", "test.com", "sample.com", "placeholder.com",
    "sentry.io", "wixpress.com", "wp.com", "wordpress.com", "cloudflare.com",
    "gravatar.com", "schema.org", "w3.org", "github.com", "gitlab.com",
    "googleapis.com", "gstatic.com", "fontawesome.com", "jsdelivr.net",
    "bootstrapcdn.com", "unpkg.com", "apache.org", "mozilla.org", "php.net"
}

JUNK_PREFIXES = {
    "user", "name", "yourname", "test", "demo", "sample", "example",
    "firstname.lastname", "john.doe", "first.last", "placeholder"
}

CF_EMAIL_REGEX = re.compile(r'data-cfemail=["\']([a-fA-F0-9]+)["\']', re.IGNORECASE)
MAILTO_REGEX = re.compile(r'href=["\']mailto:([^"\'>]+)["\']', re.IGNORECASE)
GENERIC_MAILTO_REGEX = re.compile(r'mailto:([^\s"\'<>]+)', re.IGNORECASE)


class EmailExtractor:
    """Production-grade enterprise email extractor supporting:
    - Cloudflare XOR deobfuscation (data-cfemail)
    - Full mailto: attribute parsing, parameter stripping, and multi-recipient splitting
    - HTML entity unescaping (&#64; -> @)
    - Robust anti-scraping pattern decoding ([at], (at), AT, [dot], DOT)
    - False positive & asset scrubbing (rejecting mock, tracking, and asset references).
    """

    @staticmethod
    def decode_cloudflare_email(cf_hex: str) -> str:
        """Decode Cloudflare email protection hex string using single-byte XOR key."""
        try:
            if not cf_hex or len(cf_hex) < 4:
                return ""
            key = int(cf_hex[:2], 16)
            email_chars = [chr(int(cf_hex[i:i + 2], 16) ^ key) for i in range(2, len(cf_hex), 2)]
            decoded = "".join(email_chars).strip()
            return decoded.lower() if "@" in decoded and "." in decoded else ""
        except Exception:
            return ""

    @classmethod
    def sanitize_email(cls, email: str) -> str:
        """Clean trailing punctuation, brackets, quotes, or query fragments."""
        if not email:
            return ""
        e = email.strip().lower()
        # Strip query strings if present (e.g. ?subject=...)
        if "?" in e:
            e = e.split("?")[0]
        # Strip trailing punctuation
        e = re.sub(r"[.,;:!?'\"\)>\]]+$", "", e)
        # Strip leading punctuation
        e = re.sub(r"^[<\(\[\"']+", "", e)
        return e.strip()

    @classmethod
    def is_valid_email(cls, email: str) -> bool:
        """Validate format and filter out asset extensions and junk domains."""
        if not email or "@" not in email:
            return False
        if any(email.endswith(ext) for ext in EXCLUDED_EXTENSIONS):
            return False
        parts = email.split("@")
        if len(parts) != 2:
            return False
        prefix, domain = parts[0], parts[1]
        if not prefix or not domain or "." not in domain:
            return False
        if prefix in JUNK_PREFIXES:
            return False
        if domain in JUNK_DOMAINS:
            return False
        # Filter UUID/hash false positives
        if re.match(r"^[a-f0-9]{24,}$", prefix) or re.match(r"^[a-f0-9-]{32,}$", prefix):
            return False
        # Domain must have valid TLD (at least 2 letters)
        tld = domain.split(".")[-1]
        if not tld.isalpha() or len(tld) < 2:
            return False
        return True

    @classmethod
    def extract_emails(cls, html_content: str) -> List[str]:
        """Extract all verified unique email addresses across the HTML document."""
        if not html_content:
            return []

        emails: Set[str] = set()

        # 1. Unescape HTML entities (e.g. &#64; or &commat; -> @, &#46; -> .)
        unescaped_html = html.unescape(html_content)

        # 2. Extract Cloudflare Obfuscated Emails (data-cfemail)
        cf_matches = CF_EMAIL_REGEX.findall(unescaped_html)
        for cf_hex in cf_matches:
            decoded = cls.decode_cloudflare_email(cf_hex)
            if decoded and cls.is_valid_email(decoded):
                emails.add(decoded)

        # 3. Extract direct mailto: links (including comma-separated lists & URL-encoded characters)
        mailto_matches = MAILTO_REGEX.findall(unescaped_html) + GENERIC_MAILTO_REGEX.findall(unescaped_html)
        for m_str in mailto_matches:
            # Unquote URL encoding (%40 -> @, %20 -> ' ')
            clean_mailto = urllib.parse.unquote(m_str).split("?")[0]
            # Split on commas or semicolons in case of multiple recipients
            for sub_e in re.split(r"[,;]", clean_mailto):
                sanitized = cls.sanitize_email(sub_e)
                if cls.is_valid_email(sanitized):
                    emails.add(sanitized)

        # 4. Direct Regex Matches across document
        for match in EMAIL_REGEX.findall(unescaped_html):
            sanitized = cls.sanitize_email(match)
            if cls.is_valid_email(sanitized):
                emails.add(sanitized)

        # 5. Regex Obfuscation Decoding:
        # Handles user [at] domain.com, user(at)domain[dot]com, user AT domain DOT com, user @ domain . com
        # Only matches bracketed tokens or tokens with whitespace on both sides (never normal sentence periods)
        deobfuscated = re.sub(r"\s*(\[|\(|\{)\s*(at|@)\s*(\]|\)|\})\s*|\s+(at|@)\s+", "@", unescaped_html, flags=re.IGNORECASE)
        deobfuscated = re.sub(r"\s*(\[|\(|\{)\s*(dot|\.)\s*(\]|\)|\})\s*|\s+(dot|\.)\s+", ".", deobfuscated, flags=re.IGNORECASE)
        for match in EMAIL_REGEX.findall(deobfuscated):
            sanitized = cls.sanitize_email(match)
            if cls.is_valid_email(sanitized):
                emails.add(sanitized)

        return sorted(list(emails))
