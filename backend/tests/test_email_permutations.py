import pytest
from app.services.linkedin_intelligence import LinkedInIntelligenceService
from app.validators.email_validator import EmailValidator


def test_generate_company_role_emails():
    """Verify generation of corporate role emails for any given domain."""
    domain = "automationpro.si"
    roles = LinkedInIntelligenceService.generate_company_role_emails(domain)

    assert "marketing@automationpro.si" in roles
    assert "admin@automationpro.si" in roles
    assert "info@automationpro.si" in roles
    assert "contact@automationpro.si" in roles
    assert "sales@automationpro.si" in roles
    assert "support@automationpro.si" in roles
    assert "hello@automationpro.si" in roles
    assert "office@automationpro.si" in roles
    assert len(roles) >= 10


def test_generate_person_emails():
    """Verify generation of person-specific corporate email permutations."""
    first = "Henry"
    last = "Smith"
    domain = "automationpro.si"

    personal = LinkedInIntelligenceService.generate_person_emails(first, last, domain)

    assert "henry@automationpro.si" in personal
    assert "henry.smith@automationpro.si" in personal
    assert "henrysmith@automationpro.si" in personal
    assert "hsmith@automationpro.si" in personal
    assert "henry_smith@automationpro.si" in personal
    assert "h.smith@automationpro.si" in personal
    assert "smith@automationpro.si" in personal


def test_generate_person_emails_single_name():
    """Verify personal email permutations when only first name is available."""
    first = "Henry"
    last = ""
    domain = "automationpro.si"

    personal = LinkedInIntelligenceService.generate_person_emails(first, last, domain)
    assert personal == ["henry@automationpro.si"]


def test_clean_domain():
    """Verify URL-to-clean-domain parsing."""
    assert LinkedInIntelligenceService.clean_domain("https://www.automationpro.si/about") == "automationpro.si"
    assert LinkedInIntelligenceService.clean_domain("http://automationpro.si/") == "automationpro.si"
    assert LinkedInIntelligenceService.clean_domain("subdomain.example.com") == "subdomain.example.com"
    assert LinkedInIntelligenceService.clean_domain("www.example.com:8080") == "example.com"
