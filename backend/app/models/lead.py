import datetime
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Lead(Base):
    """Production Lead ORM model storing extracted contact details, business metrics,

    multi-channel contact methods, opportunity signals, and sales intelligence.
    """

    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("scrape_jobs.id"), nullable=True)

    # Core Contact & Company Data
    company_name = Column(String(255), nullable=True)
    website = Column(String(512), index=True, nullable=True)
    email = Column(String(255), index=True, nullable=True)
    primary_email = Column(String(255), nullable=True)
    all_found_emails = Column(JSON, nullable=True)
    generated_emails = Column(JSON, nullable=True)
    email_source = Column(String(50), default="FOUND")  # FOUND or GENERATED
    email_confidence = Column(Float, default=80.0)
    mx_record_exists = Column(Boolean, default=True)
    email_status = Column(String(50), default="unverified")
    smtp_verified = Column(Boolean, nullable=True)
    deliverability_score = Column(Float, default=75.0)
    verification_details = Column(JSON, nullable=True)
    phone = Column(String(100), nullable=True)

    # Multi-Channel Contact Methods
    contact_form = Column(Boolean, default=False)
    whatsapp = Column(Boolean, default=False)
    telegram = Column(Boolean, default=False)
    google_maps = Column(Boolean, default=False)
    contact_methods = Column(JSON, nullable=True)
    contact_opportunity_score = Column(Float, default=50.0)

    # Extended Social Profiles & LinkedIn Intelligence
    linkedin = Column(String(512), nullable=True)
    company_linkedin = Column(String(512), nullable=True)
    decision_makers = Column(JSON, nullable=True)
    crawler_strategy_used = Column(String(100), default="direct_browser")
    captcha_detected = Column(Boolean, default=False)
    facebook = Column(String(512), nullable=True)
    instagram = Column(String(512), nullable=True)
    twitter = Column(String(512), nullable=True)
    youtube = Column(String(512), nullable=True)

    # Geography & Address
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)

    # Key Pages Discovered
    contact_page_found = Column(Boolean, default=False)
    contact_page_url = Column(String(512), nullable=True)
    about_page_found = Column(Boolean, default=False)
    about_page_url = Column(String(512), nullable=True)

    # Technology & Business Classification
    cms = Column(String(100), nullable=True)
    industry = Column(String(100), nullable=True)
    business_category = Column(String(100), nullable=True)
    company_size = Column(String(50), default="Small")

    # Lead Quality & Analyzers Scores
    website_score = Column(Float, default=50.0)
    seo_score = Column(Float, default=50.0)
    performance_score = Column(Float, default=50.0)
    lead_score = Column(Float, default=50.0)

    # Contact Qualification & Role
    contact_role = Column(String(100), default="Unknown")

    # Failure Analysis
    failure_reason = Column(String(512), nullable=True)

    # Opportunity Signals (JSON Flags)
    has_chatbot = Column(Boolean, default=False)
    has_booking_system = Column(Boolean, default=False)
    has_pixel = Column(Boolean, default=False)
    detected_opportunities = Column(JSON, nullable=True)

    # Sales Intelligence Engine Fields
    priority_level = Column(String(50), default="Medium")
    priority_reason = Column(Text, nullable=True)
    confidence_score = Column(Integer, default=85)
    outreach_angle = Column(Text, nullable=True)
    services_to_pitch = Column(JSON, nullable=True)

    # Visual Artifacts & Notes
    thumbnail_path = Column(String(512), nullable=True)
    notes = Column(Text, nullable=True)

    # Audit Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    job = relationship("ScrapeJob", back_populates="leads")
