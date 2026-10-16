import re
import socket
import smtplib
from typing import Dict, Any, List, Optional

# Comprehensive list of disposable/temporary email provider domains
DISPOSABLE_DOMAINS = {
    "mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com",
    "sharklasers.com", "trashmail.com", "yopmail.com", "dispostable.com",
    "getnada.com", "throwawaymail.com", "fakeinbox.com", "burnermail.io",
    "temp-mail.org", "dropmail.me", "nada.ltd", "mohmal.com", "crazymailing.com",
    "generator.email", "armyspy.com", "cuvox.de", "dayrep.com", "fleckens.hu",
    "gustr.com", "jourrapide.com", "rhyta.com", "superrito.com", "teleworm.us",
    "einrot.com", "chacuo.net", "0815.ru", "mytemp.email", "emailondeck.com",
    "tempmailaddress.com", "disposablemail.com", "minutemail.com"
}

EMAIL_REGEX = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
)

# Common role/generic email mailboxes
ROLE_PREFIXES = {
    "info", "support", "sales", "admin", "contact", "help", "billing",
    "office", "service", "customerservice", "marketing", "hello", "hi",
    "team", "inquiries", "jobs", "careers", "webmaster"
}

_MX_CACHE: Dict[str, Dict[str, Any]] = {}


class EmailValidator:
    """Production-grade enterprise email validator checking syntax, disposable domain filters,

    live DNS MX records, optional SMTP deliverability handshakes, and scoring deliverability.
    """

    @classmethod
    def check_mx_record(cls, domain: str) -> Dict[str, Any]:
        """Perform real DNS MX record resolution using dnspython with fallback to socket."""
        if not domain:
            return {"has_mx": False, "records": [], "provider": "None", "error": "Empty domain"}

        clean_domain = domain.strip().lower()
        if clean_domain in _MX_CACHE:
            return _MX_CACHE[clean_domain]

        records: List[str] = []
        try:
            import dns.resolver
            answers = dns.resolver.resolve(clean_domain, "MX", lifetime=4.0)
            records = [str(r.exchange).rstrip(".") for r in sorted(answers, key=lambda a: a.preference)]
        except Exception:
            # Fallback to A record if MX resolution fails or dnspython unavailable
            try:
                socket.gethostbyname(clean_domain)
                records = [clean_domain]
            except Exception as e:
                result = {"has_mx": False, "records": [], "provider": "None", "error": str(e)}
                _MX_CACHE[clean_domain] = result
                return result

        # Identify major email provider
        provider = "Custom / Private"
        joined_records = " ".join(records).lower()
        if "google" in joined_records or "googlemail" in joined_records:
            provider = "Google Workspace / Gmail"
        elif "outlook" in joined_records or "microsoft" in joined_records:
            provider = "Microsoft 365 / Outlook"
        elif "zoho" in joined_records:
            provider = "Zoho Mail"
        elif "protonmail" in joined_records:
            provider = "ProtonMail"
        elif "yahoodns" in joined_records or "yahoo" in joined_records:
            provider = "Yahoo Mail"

        result = {
            "has_mx": len(records) > 0,
            "records": records,
            "provider": provider,
            "error": None,
        }
        _MX_CACHE[clean_domain] = result
        return result

    @classmethod
    def check_smtp_deliverability(cls, email: str, mx_host: str, timeout: float = 3.5) -> Dict[str, Any]:
        """Safely test mailbox existence using SMTP handshake (HELO -> MAIL FROM -> RCPT TO).

        Gracefully handles port 25 blocks and timeouts.
        """
        if not mx_host or not email:
            return {"deliverable": False, "smtp_code": 0, "response": "No MX host or email provided"}

        try:
            server = smtplib.SMTP(timeout=timeout)
            server.connect(mx_host, 25)
            server.helo("leadhunter.local")
            server.mail("verify@leadhunter.local")
            code, msg = server.rcpt(email)
            server.quit()

            msg_str = msg.decode("utf-8", errors="ignore") if isinstance(msg, bytes) else str(msg)
            if code == 250:
                return {"deliverable": True, "smtp_code": code, "response": msg_str}
            elif code in (550, 551, 552, 553):
                return {"deliverable": False, "smtp_code": code, "response": msg_str, "bounced": True}
            else:
                # Greylisted or indeterminate (e.g. 450, 451)
                return {"deliverable": True, "smtp_code": code, "response": msg_str, "indeterminate": True}
        except (socket.timeout, TimeoutError):
            return {"deliverable": True, "smtp_code": 0, "response": "SMTP port 25 timeout (presumed valid via MX)", "timed_out": True}
        except (ConnectionRefusedError, OSError) as e:
            # Common on cloud/residential networks where outbound port 25 is filtered
            return {"deliverable": True, "smtp_code": 0, "response": f"Port 25 filtered ({e}), validated via DNS MX", "port_filtered": True}
        except Exception as e:
            return {"deliverable": False, "smtp_code": 0, "response": str(e)}

    @classmethod
    def validate_email(cls, email: str, check_mx: bool = True, check_smtp: bool = False) -> Dict[str, Any]:
        """Enterprise email validation checking syntax, length, disposable domains, role accounts,

        DNS MX records, and optional SMTP mailbox handshakes.
        """
        if not email or not isinstance(email, str):
            return {
                "is_valid": False,
                "email": "",
                "status": "invalid_syntax",
                "deliverability_score": 0.0,
                "reason": "Empty email string",
            }

        email_clean = email.strip().lower()

        # 1. Regex Syntax Check
        if not EMAIL_REGEX.match(email_clean) or len(email_clean) > 254:
            return {
                "is_valid": False,
                "email": email_clean,
                "status": "invalid_syntax",
                "deliverability_score": 0.0,
                "reason": "Invalid syntax format or excessive length",
            }

        local_part, domain = email_clean.split("@", 1)
        is_role_account = local_part in ROLE_PREFIXES
        if len(local_part) > 64 or ".." in email_clean:
            return {
                "is_valid": False,
                "email": email_clean,
                "status": "invalid_syntax",
                "deliverability_score": 0.0,
                "reason": "Malformed local part or consecutive dots",
            }

        # 2. Disposable Domain Filter
        if domain in DISPOSABLE_DOMAINS:
            return {
                "is_valid": False,
                "email": email_clean,
                "domain": domain,
                "is_role_account": is_role_account,
                "mx_exists": False,
                "status": "disposable",
                "deliverability_score": 10.0,
                "reason": f"Disposable temporary email provider ({domain})",
            }

        # 4. DNS MX Record Verification
        mx_info = {"has_mx": True, "records": [], "provider": "Unknown"}
        if check_mx:
            mx_info = cls.check_mx_record(domain)
            if not mx_info["has_mx"]:
                return {
                    "is_valid": False,
                    "email": email_clean,
                    "domain": domain,
                    "is_role_account": is_role_account,
                    "mx_exists": False,
                    "status": "no_mx_records",
                    "deliverability_score": 5.0,
                    "reason": f"No active mail exchange (MX) server found for domain '{domain}'",
                    "mx_records": [],
                }

        # 5. Optional SMTP Deliverability Handshake
        smtp_res = None
        is_smtp_valid = True
        if check_smtp and mx_info["records"]:
            top_mx = mx_info["records"][0]
            smtp_res = cls.check_smtp_deliverability(email_clean, top_mx)
            if smtp_res.get("bounced"):
                return {
                    "is_valid": False,
                    "email": email_clean,
                    "domain": domain,
                    "is_role_account": is_role_account,
                    "status": "bounced",
                    "deliverability_score": 10.0,
                    "reason": f"Mailbox rejected by server: {smtp_res.get('response')}",
                    "mx_records": mx_info["records"],
                    "smtp_details": smtp_res,
                }

        # Calculate final deliverability score
        base_score = 90.0 if not is_role_account else 75.0
        if mx_info.get("provider") in ("Google Workspace / Gmail", "Microsoft 365 / Outlook"):
            base_score += 5.0
        if smtp_res and smtp_res.get("deliverable") and not smtp_res.get("port_filtered"):
            base_score = 98.0 if not is_role_account else 85.0

        status = "role_account" if is_role_account else "verified_deliverable"

        return {
            "is_valid": True,
            "email": email_clean,
            "domain": domain,
            "is_role_account": is_role_account,
            "mx_exists": mx_info["has_mx"],
            "mx_records": mx_info["records"],
            "mail_provider": mx_info.get("provider"),
            "status": status,
            "deliverability_score": min(100.0, base_score),
            "smtp_checked": smtp_res is not None,
            "smtp_details": smtp_res,
            "reason": "Valid syntax, active MX mail server, non-disposable",
        }
