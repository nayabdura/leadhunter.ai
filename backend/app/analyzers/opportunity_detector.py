import re
from typing import Dict, Any, List

CHATBOT_SIGNATURES = [
    re.compile(r"tidio\.co", re.I),
    re.compile(r"intercom\.io", re.I),
    re.compile(r"drift\.com", re.I),
    re.compile(r"crisp\.chat", re.I),
    re.compile(r"tawk\.to", re.I),
    re.compile(r"livechat\.com", re.I),
    re.compile(r"zendesk\.com/embeddable", re.I),
    re.compile(r"chaport\.com", re.I),
]

BOOKING_SIGNATURES = [
    re.compile(r"calendly\.com", re.I),
    re.compile(r"acuityscheduling\.com", re.I),
    re.compile(r"booksy\.com", re.I),
    re.compile(r"squareup\.com/appointments", re.I),
    re.compile(r"mindbodyonline\.com", re.I),
    re.compile(r"simplybook\.me", re.I),
]

PIXEL_SIGNATURES = [
    re.compile(r"connect\.facebook\.net", re.I),
    re.compile(r"fbq\(", re.I),
    re.compile(r"googletagmanager\.com/gtm\.js", re.I),
]

GBP_SIGNATURES = [
    re.compile(r"google\.com/maps", re.I),
    re.compile(r"g\.page", re.I),
    re.compile(r"maps\.google\.com", re.I),
]

WHATSAPP_SIGNATURES = [
    re.compile(r"wa\.me/", re.I),
    re.compile(r"api\.whatsapp\.com", re.I),
    re.compile(r"whatsapp://", re.I),
]


class OpportunityDetector:
    """Detects missing digital infrastructure capabilities on prospect websites to generate high-margin agency pitch opportunities."""

    @staticmethod
    def detect_opportunities(html_content: str, emails_found: bool, phones_found: bool) -> Dict[str, Any]:
        if not html_content:
            return {
                "has_chatbot": False,
                "has_booking_system": False,
                "has_pixel": False,
                "has_contact_form": False,
                "has_gbp": False,
                "has_whatsapp": False,
                "opportunities": ["Missing Website Content"],
            }

        # 1. Chatbot Check
        has_chatbot = any(sig.search(html_content) for sig in CHATBOT_SIGNATURES)

        # 2. Booking System Check
        has_booking = any(sig.search(html_content) for sig in BOOKING_SIGNATURES)

        # 3. Pixel Check
        has_pixel = any(sig.search(html_content) for sig in PIXEL_SIGNATURES)

        # 4. Contact Form Check
        has_contact_form = "<form" in html_content.lower() or "input type=\"submit\"" in html_content.lower()

        # 5. Google Business Profile Link Check
        has_gbp = any(sig.search(html_content) for sig in GBP_SIGNATURES)

        # 6. WhatsApp Button Check
        has_whatsapp = any(sig.search(html_content) for sig in WHATSAPP_SIGNATURES)

        # Flag Opportunities
        opportunities: List[str] = []

        if not has_chatbot:
            opportunities.append("No AI Chatbot")

        if not has_booking:
            opportunities.append("No Booking Widget")

        if not has_pixel:
            opportunities.append("Missing Meta Pixel")

        if not has_contact_form:
            opportunities.append("No Contact Form")

        if not has_whatsapp:
            opportunities.append("No WhatsApp Chat Button")

        return {
            "has_chatbot": has_chatbot,
            "has_booking_system": has_booking,
            "has_pixel": has_pixel,
            "has_contact_form": has_contact_form,
            "has_gbp": has_gbp,
            "has_whatsapp": has_whatsapp,
            "opportunities": opportunities,
        }
