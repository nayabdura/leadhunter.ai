from typing import Dict, Any, List


class SalesIntelligenceEngine:
    """Deterministic, rule-based Lead Priority & Outreach Preparation Engine."""

    @staticmethod
    def generate_intelligence(
        company_name: str,
        website: str,
        cms: str,
        has_email: bool,
        has_phone: bool,
        has_linkedin: bool,
        contact_page_found: bool,
        opp_data: Dict[str, Any],
        seo_score: float,
        website_score: float,
    ) -> Dict[str, Any]:
        has_chatbot = opp_data.get("has_chatbot", False)
        has_booking = opp_data.get("has_booking_system", False)
        has_pixel = opp_data.get("has_pixel", False)

        services_to_pitch: List[str] = []

        # 1. Deterministic Rule-Based Services to Pitch
        if not has_chatbot:
            services_to_pitch.append("AI Chatbot Implementation")

        if not has_booking:
            services_to_pitch.append("Automated Booking System")

        if seo_score < 70.0:
            services_to_pitch.append("On-Page SEO Optimization")

        if "Elementor" in cms or "WordPress" in cms:
            services_to_pitch.append("Website Speed Optimization")

        if not has_pixel:
            services_to_pitch.append("Meta Ads Setup & Pixel Integration")

        if cms in ["Custom / Generic", "Unknown"] or website_score < 60.0:
            services_to_pitch.append("Modern Website Redesign")

        # 2. Numeric Priority Lead Scoring
        numeric_score = 0
        if website and website != "https://example.com":
            numeric_score += 20
        if has_email:
            numeric_score += 20
        if has_phone:
            numeric_score += 10
        if has_linkedin:
            numeric_score += 10
        if not has_chatbot:
            numeric_score += 15
        if not has_booking:
            numeric_score += 10
        if seo_score < 70.0:
            numeric_score += 10
        if contact_page_found:
            numeric_score += 5

        numeric_score = min(100, numeric_score)

        # Priority Tiers
        if numeric_score >= 85:
            priority_level = "Hot Lead 🔥"
        elif numeric_score >= 65:
            priority_level = "Warm Lead ⚡"
        else:
            priority_level = "Cold Lead ❄️"

        # 3. Structured Outreach Angle Bundle
        display_name = company_name if company_name and company_name != "Unknown Company" else "your website"

        if not has_chatbot:
            observation = "No AI chatbot detected."
            impact = "Visitors may leave without asking questions outside business hours."
            rec_service = "AI Chatbot Implementation"
            email_hook = (
                f"I noticed {display_name} doesn't currently offer instant visitor assistance after hours, "
                "which could mean missed customer inquiries."
            )
        elif not has_booking:
            observation = "No online appointment booking widget detected."
            impact = "Prospects must call or email manually, creating scheduling friction."
            rec_service = "Automated Booking System"
            email_hook = (
                f"I took a look at {display_name} and noticed booking appointments requires a manual email or phone call. "
                "An automated widget would let clients book 24/7."
            )
        elif seo_score < 70.0:
            observation = "Sub-optimal search meta tags and heading structures."
            impact = "Competitors may rank higher in local search results."
            rec_service = "On-Page SEO Optimization"
            email_hook = (
                f"I was reviewing local search results for {display_name} and noticed a few quick meta tag improvements "
                "that could boost your Google visibility."
            )
        else:
            observation = "Website structure is functional but lacks modern conversion triggers."
            impact = "Site traffic could convert at higher percentages with optimized CTAs."
            rec_service = "Website Modernization & Speed Optimization"
            email_hook = (
                f"I visited {display_name} today and noticed a few strategic conversion enhancements that could help increase incoming inquiries."
            )

        priority_reason = (
            f"Scored {numeric_score}/100. Key opportunities: {', '.join(services_to_pitch[:2]) if services_to_pitch else 'Direct Outreach'}."
        )

        return {
            "priority_level": priority_level,
            "priority_reason": priority_reason,
            "numeric_score": numeric_score,
            "confidence_score": min(98, numeric_score + 5),
            "outreach_angle": email_hook,
            "structured_outreach": {
                "observation": observation,
                "impact": impact,
                "recommended_service": rec_service,
                "email_hook": email_hook,
            },
            "services_to_pitch": services_to_pitch,
        }
