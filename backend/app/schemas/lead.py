from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, HttpUrl, Field, ConfigDict


class LeadBase(BaseModel):
    company_name: Optional[str] = None
    website: Optional[str] = None
    email: Optional[str] = None
    primary_email: Optional[str] = None
    all_found_emails: Optional[List[str]] = None
    generated_emails: Optional[List[str]] = None
    email_source: Optional[str] = "FOUND"
    email_confidence: Optional[float] = 80.0
    mx_record_exists: bool = True
    email_status: Optional[str] = "unverified"
    smtp_verified: Optional[bool] = None
    deliverability_score: Optional[float] = 75.0
    verification_details: Optional[dict] = None
    phone: Optional[str] = None

    contact_form: bool = False
    whatsapp: bool = False
    telegram: bool = False
    google_maps: bool = False
    contact_methods: Optional[List[str]] = None
    contact_opportunity_score: Optional[float] = 50.0

    linkedin: Optional[str] = None
    company_linkedin: Optional[str] = None
    decision_makers: Optional[List[dict]] = None
    crawler_strategy_used: Optional[str] = "direct_browser"
    captcha_detected: bool = False
    facebook: Optional[str] = None
    instagram: Optional[str] = None
    twitter: Optional[str] = None
    youtube: Optional[str] = None

    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    contact_page_found: bool = False
    contact_page_url: Optional[str] = None
    about_page_found: bool = False
    about_page_url: Optional[str] = None

    cms: Optional[str] = None
    industry: Optional[str] = None
    business_category: Optional[str] = None
    company_size: Optional[str] = "Small"

    website_score: Optional[float] = 50.0
    seo_score: Optional[float] = 50.0
    performance_score: Optional[float] = 50.0
    lead_score: Optional[float] = 50.0

    contact_role: Optional[str] = "Unknown"
    failure_reason: Optional[str] = None

    has_chatbot: bool = False
    has_booking_system: bool = False
    has_pixel: bool = False
    detected_opportunities: Optional[List[str]] = None

    priority_level: Optional[str] = "Medium"
    priority_reason: Optional[str] = None
    confidence_score: Optional[int] = 85
    outreach_angle: Optional[str] = None
    services_to_pitch: Optional[List[str]] = None

    thumbnail_path: Optional[str] = None
    notes: Optional[str] = None


class LeadCreate(LeadBase):
    job_id: Optional[int] = None


class LeadUpdate(LeadBase):
    pass


class LeadResponse(LeadBase):
    id: int
    job_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
