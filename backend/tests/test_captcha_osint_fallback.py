import pytest
from unittest.mock import AsyncMock, patch
from app.services.browser_manager import browser_manager
from app.scrapers.website_scraper import WebsiteScraper


@pytest.mark.asyncio
async def test_osint_lead_fallback_on_captcha_blocked():
    """Verify that when a website is blocked by Cloudflare/Captcha, the scraper pivots
    to OSINT & LinkedIn fallback, producing a rich lead record with verified permutations.
    """
    scraper = WebsiteScraper(browser_manager)
    target_url = "https://automationpro.si"
    domain = "automationpro.si"

    lead_data = await scraper._osint_lead_fallback(
        target_url=target_url,
        domain=domain,
        reason="Cloudflare Turnstile Interception",
    )

    assert lead_data is not None
    assert lead_data["website"] == target_url
    assert lead_data["company_name"] == "Automationpro"
    assert lead_data["captcha_detected"] is True
    assert lead_data["crawler_strategy_used"] == "osint_search_engine"
    assert len(lead_data["generated_emails"]) >= 10
    assert "marketing@automationpro.si" in lead_data["generated_emails"]
    assert "admin@automationpro.si" in lead_data["generated_emails"]
    assert "info@automationpro.si" in lead_data["generated_emails"]
    assert "contact@automationpro.si" in lead_data["generated_emails"]
    assert lead_data["email_source"] == "GENERATED"
    assert lead_data["lead_score"] > 0


@pytest.mark.asyncio
async def test_scraper_run_auto_pivots_on_failed_navigation():
    """Verify that WebsiteScraper.run automatically invokes the fallback when navigate_with_anti_bot_fallback fails."""
    scraper = WebsiteScraper(browser_manager)

    # Mock navigate_with_anti_bot_fallback to simulate bot challenge on all browsers
    with patch.object(
        scraper.browser_manager,
        "navigate_with_anti_bot_fallback",
        new=AsyncMock(return_value={
            "success": False,
            "page": None,
            "tab_id": None,
            "html": None,
            "title": "",
            "browser_used": None,
            "captcha_detected": True,
            "reason": "Cloudflare Ray ID Block",
        }),
    ):
        results = await scraper.run("https://shielded-site-example.com")
        assert len(results) == 1
        lead = results[0]
        assert lead["captcha_detected"] is True
        assert lead["crawler_strategy_used"] == "osint_search_engine"
        assert "marketing@shielded-site-example.com" in lead["generated_emails"]
        assert "admin@shielded-site-example.com" in lead["generated_emails"]
