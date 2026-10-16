import re
from typing import Dict, Any


class PhoneValidator:
    """Validates phone numbers, strips invalid characters, and checks digit lengths."""

    @staticmethod
    def validate_phone(phone: str) -> Dict[str, Any]:
        if not phone or not isinstance(phone, str):
            return {"is_valid": False, "reason": "Empty phone number"}

        raw_phone = phone.strip()
        # Extract digits only
        digits_only = re.sub(r"\D", "", raw_phone)

        if len(digits_only) < 7:
            return {"is_valid": False, "reason": "Phone number too short (<7 digits)"}

        if len(digits_only) > 15:
            return {"is_valid": False, "reason": "Phone number too long (>15 digits)"}

        # Format standardized display (e.g. +1 800-555-0199 or clean digits)
        is_international = raw_phone.startswith("+")
        formatted = f"+{digits_only}" if is_international else digits_only

        return {
            "is_valid": True,
            "raw_phone": raw_phone,
            "digits_only": digits_only,
            "formatted": formatted,
            "is_international": is_international,
            "reason": "Valid digit length",
        }
