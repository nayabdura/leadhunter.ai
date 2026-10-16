import csv
import json
import io
from typing import List
from app.models.lead import Lead


class ExportService:
    """Export engine generating standard CSV, JSON, and pre-formatted Outreach Platform CSV schemas."""

    @staticmethod
    def export_to_csv(leads: List[Lead]) -> str:
        """Export leads to standard CSV format."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "ID", "Company", "Website", "Primary Email", "Secondary Emails", "All Emails", "Discovered Email Count",
            "Generated Emails", "Email Source", "Confidence", "MX Verified", "Contact Opportunity Score", "Phone",
            "WhatsApp", "Contact Form", "Booking", "Business Category", "Company Size", "Country", "Priority",
            "Lead Score", "Outreach Hook", "LinkedIn", "Facebook", "Instagram"
        ])

        for lead in leads:
            all_emails = lead.all_found_emails or []
            primary_e = lead.primary_email or lead.email or ""
            sec_emails = [e for e in all_emails if e != primary_e]
            sec_emails_str = ", ".join(sec_emails)
            all_emails_str = ", ".join(all_emails) if all_emails else primary_e
            gen_emails_str = ", ".join(lead.generated_emails) if lead.generated_emails else ""

            writer.writerow([
                lead.id, lead.company_name, lead.website, primary_e, sec_emails_str, all_emails_str,
                len(all_emails) if all_emails else (1 if primary_e else 0), gen_emails_str,
                lead.email_source or "FOUND", f"{lead.email_confidence or 80.0}%", "Yes" if lead.mx_record_exists else "No",
                lead.contact_opportunity_score or 50.0, lead.phone, "Yes" if lead.whatsapp else "No",
                "Yes" if lead.contact_form else "No", "Yes" if lead.has_booking_system else "No",
                lead.business_category or "Other", lead.company_size or "Small", lead.country or "USA",
                lead.priority_level, lead.lead_score, lead.outreach_angle, lead.linkedin, lead.facebook, lead.instagram
            ])

        return output.getvalue()

    @staticmethod
    def export_to_outreach_csv(leads: List[Lead]) -> str:
        """Export leads matching exact requested Outreach Platform & Contact Intelligence schema."""
        output = io.StringIO()
        writer = csv.writer(output)

        # Outreach Platform & Contact Intelligence schema
        writer.writerow([
            "Company", "Website", "Primary Email", "Secondary Email", "All Emails", "Phone", "Industry",
            "Priority", "Lead Score", "Outreach Hook", "Generated Emails", "Email Source", "Confidence",
            "MX Verified", "Contact Opportunity Score", "WhatsApp", "Contact Form",
            "Booking", "LinkedIn", "Facebook", "Instagram"
        ])

        for lead in leads:
            all_emails = lead.all_found_emails or []
            primary_e = lead.primary_email or lead.email or ""
            sec_emails = [e for e in all_emails if e != primary_e]
            sec_email_first = sec_emails[0] if sec_emails else ""
            all_emails_str = ", ".join(all_emails) if all_emails else primary_e
            gen_emails_str = ", ".join(lead.generated_emails) if lead.generated_emails else ""

            writer.writerow([
                lead.company_name or "",
                lead.website or "",
                primary_e,
                sec_email_first,
                all_emails_str,
                lead.phone or "",
                lead.industry or lead.business_category or "Other",
                lead.priority_level or "Medium",
                lead.lead_score or 50.0,
                lead.outreach_angle or "",
                gen_emails_str,
                lead.email_source or "FOUND",
                f"{lead.email_confidence or 80.0}%",
                "Yes" if lead.mx_record_exists else "No",
                lead.contact_opportunity_score or 50.0,
                "Yes" if lead.whatsapp else "No",
                "Yes" if lead.contact_form else "No",
                "Yes" if lead.has_booking_system else "No",
                lead.linkedin or "",
                lead.facebook or "",
                lead.instagram or ""
            ])

        return output.getvalue()

    @staticmethod
    def export_to_json(leads: List[Lead]) -> str:
        """Export leads to structured JSON array."""
        lead_dicts = []
        for lead in leads:
            lead_dicts.append({
                "id": lead.id,
                "company_name": lead.company_name,
                "website": lead.website,
                "email": lead.email,
                "primary_email": lead.primary_email,
                "all_found_emails": lead.all_found_emails,
                "generated_emails": lead.generated_emails,
                "email_source": lead.email_source,
                "email_confidence": lead.email_confidence,
                "mx_record_exists": lead.mx_record_exists,
                "contact_opportunity_score": lead.contact_opportunity_score,
                "phone": lead.phone,
                "contact_methods": lead.contact_methods,
                "business_category": lead.business_category,
                "company_size": lead.company_size,
                "country": lead.country,
                "priority_level": lead.priority_level,
                "priority_reason": lead.priority_reason,
                "lead_score": lead.lead_score,
                "contact_role": lead.contact_role,
                "website_score": lead.website_score,
                "seo_score": lead.seo_score,
                "performance_score": lead.performance_score,
                "cms": lead.cms,
                "has_chatbot": lead.has_chatbot,
                "has_booking_system": lead.has_booking_system,
                "has_pixel": lead.has_pixel,
                "detected_opportunities": lead.detected_opportunities,
                "outreach_angle": lead.outreach_angle,
                "services_to_pitch": lead.services_to_pitch,
                "company_linkedin": lead.company_linkedin,
                "decision_makers": lead.decision_makers,
                "crawler_strategy_used": lead.crawler_strategy_used,
                "captcha_detected": lead.captcha_detected,
                "socials": {
                    "linkedin": lead.linkedin,
                    "company_linkedin": lead.company_linkedin,
                    "facebook": lead.facebook,
                    "instagram": lead.instagram,
                    "twitter": lead.twitter,
                    "youtube": lead.youtube,
                },
                "thumbnail_path": lead.thumbnail_path,
                "created_at": lead.created_at.isoformat() if lead.created_at else None,
            })
        return json.dumps(lead_dicts, indent=2)
