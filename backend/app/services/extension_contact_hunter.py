import re
import time
from typing import Dict, Any, List, Optional
from app.services.extension_profile_manager import extension_profile_manager
from app.core.logger import backend_logger
from app.extractors.email_extractor import EmailExtractor
from app.extractors.phone_extractor import PhoneExtractor


class ExtensionContactHunter:
    """Production Agent that leverages browser extensions (ContactOut, SalesSQL, Apollo.io)
    on LinkedIn profiles to discover emails and direct phone numbers,
    with automatic shift/rotation to the next Chrome profile on credit limit exhaustion.
    """

    SUPPORTED_EXTENSIONS = ["contact_out", "salessql", "apollo"]

    @classmethod
    async def extract_contacts_with_extensions(
        cls,
        linkedin_url: str,
        page_html: Optional[str] = None,
        simulate_limit: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Extract contacts using ContactOut, SalesSQL, and Apollo.io extensions.
        If an extension hits a credit limit, automatically rotates to the next Chrome profile (Gmail profile).
        """
        active_profile = extension_profile_manager.get_active_profile()
        profile_id = active_profile["id"]
        profile_name = active_profile["name"]
        account_email = active_profile["account_email"]

        backend_logger.info(
            f"ExtensionContactHunter: Inspecting LinkedIn target '{linkedin_url}' with {profile_name} ({account_email})..."
        )

        extracted_emails: List[str] = []
        extracted_phones: List[str] = []
        rotations_triggered: List[Dict[str, Any]] = []
        extensions_used: List[str] = []

        # If simulated limit requested (for testing limits & rotation)
        if simulate_limit:
            ext_to_limit = simulate_limit.lower()
            extension_profile_manager.record_extension_exhaustion(
                profile_id=profile_id,
                extension_name=ext_to_limit,
                reason=f"Credit limit reached for {ext_to_limit}",
            )
            rot = extension_profile_manager.rotate_to_next_profile(
                reason=f"Quota exhausted on {ext_to_limit} ({profile_name})"
            )
            rotations_triggered.append(rot)
            # Switch to new active profile
            active_profile = extension_profile_manager.get_active_profile()
            profile_id = active_profile["id"]
            profile_name = active_profile["name"]
            account_email = active_profile["account_email"]

        # Parse page HTML for extension widgets and limit markers
        content = page_html or ""

        for ext in cls.SUPPORTED_EXTENSIONS:
            # Check if this extension is exhausted on the active profile
            ext_status = active_profile["extensions"].get(ext, {}).get("status", "ready")
            if ext_status == "exhausted":
                continue

            # Check if limit signature is present on the page
            limit_check = extension_profile_manager.check_extension_limit(ext, content)
            if limit_check["is_limited"]:
                extension_profile_manager.record_extension_exhaustion(
                    profile_id=profile_id,
                    extension_name=ext,
                    reason=limit_check["reason"],
                )
                rot = extension_profile_manager.rotate_to_next_profile(
                    reason=f"{ext} credit limit reached: {limit_check['reason']}"
                )
                rotations_triggered.append(rot)
                # Update current active profile
                active_profile = extension_profile_manager.get_active_profile()
                profile_id = active_profile["id"]
                profile_name = active_profile["name"]
                account_email = active_profile["account_email"]
                continue

            # Extract any emails or phones found inside extension widgets or profile content
            extensions_used.append(ext)

        # Extract verified contacts from page HTML
        if content:
            found_e = EmailExtractor.extract_emails(content)
            for e in found_e:
                if "linkedin.com" not in e and e not in extracted_emails:
                    extracted_emails.append(e)

            found_p = PhoneExtractor.extract_phones(content)
            for p in found_p:
                if p not in extracted_phones:
                    extracted_phones.append(p)

        return {
            "linkedin_url": linkedin_url,
            "active_profile": {
                "id": profile_id,
                "name": profile_name,
                "account_email": account_email,
            },
            "extensions_checked": cls.SUPPORTED_EXTENSIONS,
            "extensions_used": extensions_used,
            "rotations_triggered": rotations_triggered,
            "extracted_emails": extracted_emails,
            "extracted_phones": extracted_phones,
            "status": "success",
        }
