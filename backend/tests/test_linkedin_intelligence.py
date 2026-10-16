import pytest
from app.services.linkedin_intelligence import LinkedInIntelligenceService


def test_parse_linkedin_person_snippet_standard():
    """Verify parsing of standard LinkedIn search snippets with name, title, and company."""
    title = "Henry Smith - Chief Executive Officer - Automation Pro | LinkedIn"
    snippet = "Houston, Texas, United States. Experienced CEO and founder leading automation teams."
    link = "https://www.linkedin.com/in/henry-smith-12345?originalSubdomain=es"

    parsed = LinkedInIntelligenceService.parse_linkedin_person_snippet(title, snippet, link)
    assert parsed is not None
    assert parsed["name"] == "Henry Smith"
    assert parsed["first_name"] == "Henry"
    assert parsed["last_name"] == "Smith"
    assert "Chief Executive Officer" in parsed["title"]
    assert parsed["linkedin_url"] == "https://www.linkedin.com/in/henry-smith-12345"


def test_parse_linkedin_person_snippet_variations():
    """Verify parsing with different title separators and honorifics."""
    title = "Jane Miller, MBA - Founder & Managing Director at Acme Corp - LinkedIn"
    snippet = "Founder and Managing Director at Acme Corp."
    link = "https://www.linkedin.com/in/jane-miller-corp"

    parsed = LinkedInIntelligenceService.parse_linkedin_person_snippet(title, snippet, link)
    assert parsed is not None
    assert parsed["first_name"] == "Jane"
    assert "Founder" in parsed["title"]


def test_parse_linkedin_non_person_rejected():
    """Verify that directory and non-human snippets (Jobs, Company, About) are ignored."""
    title = "Jobs at Automation Pro | LinkedIn"
    link = "https://www.linkedin.com/in/jobs-automation-pro"
    assert LinkedInIntelligenceService.parse_linkedin_person_snippet(title, "", link) is None

    title2 = "Top 10 Roofing Companies in Houston | LinkedIn"
    link2 = "https://www.linkedin.com/in/top-10-roofing"
    assert LinkedInIntelligenceService.parse_linkedin_person_snippet(title2, "", link2) is None


@pytest.mark.asyncio
async def test_enrich_lead_orchestration():
    """Verify enrich_lead workflow generates permutations and aggregates personal/role emails."""
    res = await LinkedInIntelligenceService.enrich_lead(
        company_name="Automation Pro",
        domain="automationpro.si",
    )
    assert "domain" in res
    assert res["domain"] == "automationpro.si"
    assert "role_emails" in res
    assert "marketing@automationpro.si" in res["role_emails"]
    assert "admin@automationpro.si" in res["role_emails"]
    assert "all_generated_emails" in res
    assert len(res["all_generated_emails"]) >= 10
