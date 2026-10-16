import os
import json
import time
from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.core.logger import backend_logger

DEFAULT_PROFILES = [
    {
        "id": "profile_1",
        "name": "Chrome Profile 1 (Primary Gmail)",
        "account_email": "primary.leadgen@gmail.com",
        "user_data_dir": os.path.join(settings.DOWNLOADS_DIR, "..", "chrome_profiles", "profile_1"),
        "extensions": {
            "contact_out": {"status": "ready", "credits_remaining": 50, "last_used": None, "exhaustion_reason": None},
            "salessql": {"status": "ready", "credits_remaining": 40, "last_used": None, "exhaustion_reason": None},
            "apollo": {"status": "ready", "credits_remaining": 60, "last_used": None, "exhaustion_reason": None},
        },
    },
    {
        "id": "profile_2",
        "name": "Chrome Profile 2 (Secondary Gmail)",
        "account_email": "secondary.leadgen@gmail.com",
        "user_data_dir": os.path.join(settings.DOWNLOADS_DIR, "..", "chrome_profiles", "profile_2"),
        "extensions": {
            "contact_out": {"status": "ready", "credits_remaining": 50, "last_used": None, "exhaustion_reason": None},
            "salessql": {"status": "ready", "credits_remaining": 40, "last_used": None, "exhaustion_reason": None},
            "apollo": {"status": "ready", "credits_remaining": 60, "last_used": None, "exhaustion_reason": None},
        },
    },
    {
        "id": "profile_3",
        "name": "Chrome Profile 3 (Tertiary Gmail)",
        "account_email": "backup.leadgen@gmail.com",
        "user_data_dir": os.path.join(settings.DOWNLOADS_DIR, "..", "chrome_profiles", "profile_3"),
        "extensions": {
            "contact_out": {"status": "ready", "credits_remaining": 50, "last_used": None, "exhaustion_reason": None},
            "salessql": {"status": "ready", "credits_remaining": 40, "last_used": None, "exhaustion_reason": None},
            "apollo": {"status": "ready", "credits_remaining": 60, "last_used": None, "exhaustion_reason": None},
        },
    },
]

EXTENSION_LIMIT_SIGNATURES = {
    "contact_out": {
        "text_patterns": [
            "out of credits",
            "0 credits remaining",
            "monthly limit reached",
            "upgrade your contactout plan",
            "contactout credit limit",
            "0/50 credits",
            "upgrade to view contact",
            "get more credits",
        ],
        "dom_selectors": [
            ".contactout-modal-upgrade",
            "[data-test='contactout-limit']",
            ".co-credits-zero",
            ".contactout-limit-banner",
        ],
    },
    "salessql": {
        "text_patterns": [
            "salessql limit reached",
            "salesql limit reached",
            "daily limit exceeded",
            "upgrade salessql",
            "upgrade salesql",
            "0 free credits remaining",
            "0 credits left",
            "upgrade your salessql plan",
            "upgrade your salesql plan",
        ],
        "dom_selectors": [
            ".salesql-upgrade-banner",
            ".salesql-limit-reached",
            "[data-salesql='exhausted']",
        ],
    },
    "apollo": {
        "text_patterns": [
            "you have reached your export limit",
            "0 email credits",
            "upgrade to view mobile number",
            "monthly credit limit reached",
            "apollo credit limit",
            "out of phone numbers",
            "upgrade your apollo plan",
        ],
        "dom_selectors": [
            ".apollo-credit-exhausted",
            "[data-apollo='out-of-credits']",
            ".apollo-upgrade-prompt",
        ],
    },
}


class ExtensionProfileManager:
    """Production manager for Chrome persistent session profiles, Gmail accounts,
    and automatic profile rotation when ContactOut, SalesSQL, or Apollo.io hit credit limits.
    """

    def __init__(self):
        self._profiles_dir = os.path.abspath(os.path.join(os.getcwd(), "chrome_profiles"))
        os.makedirs(self._profiles_dir, exist_ok=True)
        self._registry_file = os.path.join(self._profiles_dir, "profiles_registry.json")
        self._active_profile_id: str = "profile_1"
        self._profiles: List[Dict[str, Any]] = []
        self._load_registry()

    def _load_registry(self) -> None:
        """Load profile registry from JSON file or initialize with defaults."""
        if os.path.exists(self._registry_file):
            try:
                with open(self._registry_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._profiles = data.get("profiles", DEFAULT_PROFILES)
                    self._active_profile_id = data.get("active_profile_id", "profile_1")
                    return
            except Exception as e:
                backend_logger.warning(f"Could not read profiles registry: {e}. Reinitializing defaults.")

        self._profiles = DEFAULT_PROFILES
        self._active_profile_id = "profile_1"
        self._save_registry()

    def _save_registry(self) -> None:
        """Persist profile state and extension quotas to disk."""
        try:
            with open(self._registry_file, "w", encoding="utf-8") as f:
                json.dump({
                    "active_profile_id": self._active_profile_id,
                    "updated_at": time.time(),
                    "profiles": self._profiles,
                }, f, indent=2)
        except Exception as e:
            backend_logger.error(f"Failed to persist profiles registry: {e}")

    def list_profiles(self) -> List[Dict[str, Any]]:
        """Return all registered Chrome profiles and their extension quota statuses."""
        return self._profiles

    def get_active_profile(self) -> Dict[str, Any]:
        """Get the currently active profile record."""
        for p in self._profiles:
            if p["id"] == self._active_profile_id:
                return p
        return self._profiles[0] if self._profiles else DEFAULT_PROFILES[0]

    def set_active_profile(self, profile_id: str) -> bool:
        """Explicitly switch to a specified Chrome profile."""
        for p in self._profiles:
            if p["id"] == profile_id:
                self._active_profile_id = profile_id
                self._save_registry()
                backend_logger.info(f"Switched active Chrome profile to '{p['name']}' ({p['account_email']})")
                return True
        return False

    def check_extension_limit(self, extension_name: str, page_content: str, dom_selectors_found: Optional[List[str]] = None) -> Dict[str, Any]:
        """Detect whether an extension (contact_out, salessql, apollo) has hit its credit limit
        based on page content text tokens or modal DOM selectors.
        """
        ext_key = extension_name.lower().replace("-", "_").replace(".", "")
        if "contact" in ext_key:
            ext_key = "contact_out"
        elif "sales" in ext_key:
            ext_key = "salessql"
        elif "apollo" in ext_key:
            ext_key = "apollo"

        config = EXTENSION_LIMIT_SIGNATURES.get(ext_key)
        if not config:
            return {"is_limited": False, "reason": None}

        low_content = (page_content or "").lower()

        # Check text signatures
        for pat in config["text_patterns"]:
            if pat in low_content:
                return {
                    "is_limited": True,
                    "extension": ext_key,
                    "reason": f"Credit limit keyword detected: '{pat}'",
                }

        # Check DOM selectors if provided
        if dom_selectors_found:
            for sel in dom_selectors_found:
                if sel in config["dom_selectors"]:
                    return {
                        "is_limited": True,
                        "extension": ext_key,
                        "reason": f"Credit limit modal element detected: '{sel}'",
                    }

        return {"is_limited": False, "reason": None}

    def record_extension_exhaustion(self, profile_id: str, extension_name: str, reason: str) -> None:
        """Mark an extension as exhausted on a given profile."""
        ext_key = extension_name.lower().replace("-", "_").replace(".", "")
        if "contact" in ext_key:
            ext_key = "contact_out"
        elif "sales" in ext_key:
            ext_key = "salessql"
        elif "apollo" in ext_key:
            ext_key = "apollo"

        for p in self._profiles:
            if p["id"] == profile_id:
                if ext_key in p["extensions"]:
                    p["extensions"][ext_key]["status"] = "exhausted"
                    p["extensions"][ext_key]["credits_remaining"] = 0
                    p["extensions"][ext_key]["last_used"] = time.time()
                    p["extensions"][ext_key]["exhaustion_reason"] = reason
                break
        self._save_registry()
        backend_logger.warning(
            f"Extension '{ext_key}' reached credit limit on {profile_id}. Reason: {reason}"
        )

    def rotate_to_next_profile(self, reason: str = "Extension quota exhausted") -> Dict[str, Any]:
        """Rotate the active profile to the next available Chrome/Gmail profile in the pool.
        Cycles through profile_1 -> profile_2 -> profile_3.
        """
        if not self._profiles:
            self._profiles = DEFAULT_PROFILES

        current_idx = 0
        for idx, p in enumerate(self._profiles):
            if p["id"] == self._active_profile_id:
                current_idx = idx
                break

        # Move to next index (circular wrap)
        next_idx = (current_idx + 1) % len(self._profiles)
        next_profile = self._profiles[next_idx]
        prev_profile_id = self._active_profile_id

        self._active_profile_id = next_profile["id"]
        self._save_registry()

        backend_logger.info(
            f"ROTATION TRIGGERED ({reason}): Shifted from '{prev_profile_id}' to '{next_profile['id']}' ({next_profile['name']})"
        )

        return {
            "previous_profile_id": prev_profile_id,
            "active_profile": next_profile,
            "rotation_reason": reason,
            "timestamp": time.time(),
        }

    def reset_all_limits(self) -> None:
        """Reset credit limits for all profiles and extensions (new day / billing cycle)."""
        for p in self._profiles:
            for ext_data in p["extensions"].values():
                ext_data["status"] = "ready"
                ext_data["credits_remaining"] = 50
                ext_data["exhaustion_reason"] = None
        self._save_registry()
        backend_logger.info("Reset extension credit limits across all Chrome profiles to 'ready'.")


extension_profile_manager = ExtensionProfileManager()
