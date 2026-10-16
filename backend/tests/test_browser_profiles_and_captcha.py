import pytest
from app.services.browser_manager import BrowserManager, BROWSER_PROFILES


def test_browser_profiles_defined():
    """Verify that multi-browser simulation presets (Chrome, Edge, Brave, Opera, Firefox) are configured."""
    assert "chrome" in BROWSER_PROFILES
    assert "edge" in BROWSER_PROFILES
    assert "brave" in BROWSER_PROFILES
    assert "opera" in BROWSER_PROFILES
    assert "firefox" in BROWSER_PROFILES

    # Check that each profile contains a realistic user-agent
    for name, prof in BROWSER_PROFILES.items():
        assert "user_agent" in prof
        assert len(prof["user_agent"]) > 20


def test_detect_bot_interstitial_cloudflare():
    """Verify detection of Cloudflare Turnstile & challenge interstitials."""
    cf_html = """
    <html>
        <head><title>Just a moment...</title></head>
        <body>
            <div id="cf-turnstile"></div>
            <script src="https://challenges.cloudflare.com/turnstile/v0/api.js"></script>
            <p>Cloudflare Ray ID: 8937123987123</p>
        </body>
    </html>
    """
    res = BrowserManager.detect_bot_interstitial(cf_html, title="Just a moment...")
    assert res["is_blocked"] is True
    assert res["block_type"] == "cloudflare"


def test_detect_bot_interstitial_recaptcha():
    """Verify detection of reCAPTCHA / hCaptcha challenges."""
    captcha_html = """
    <html>
        <head><title>Security Check</title></head>
        <body>
            <p>Please verify you are human to continue.</p>
            <div class="g-recaptcha" data-sitekey="xyz"></div>
        </body>
    </html>
    """
    res = BrowserManager.detect_bot_interstitial(captcha_html, title="Security Check")
    assert res["is_blocked"] is True
    assert res["block_type"] in ["captcha", "bot_shield"]


def test_detect_bot_interstitial_403_forbidden():
    """Verify detection of HTTP 403 Forbidden / Access Denied blocks."""
    forbidden_html = "<html><head><title>403 Forbidden</title></head><body><h1>Access Denied</h1></body></html>"
    res = BrowserManager.detect_bot_interstitial(forbidden_html, title="403 Forbidden", status_code=403)
    assert res["is_blocked"] is True


def test_detect_clean_page():
    """Verify that normal legitimate company pages are not falsely flagged as blocked."""
    clean_html = """
    <html>
        <head><title>Automation Pro - Enterprise AI Solutions</title></head>
        <body>
            <h1>Welcome to Automation Pro</h1>
            <p>Contact us at info@automationpro.si or call 123-456-7890</p>
        </body>
    </html>
    """
    res = BrowserManager.detect_bot_interstitial(clean_html, title="Automation Pro - Enterprise AI Solutions", status_code=200)
    assert res["is_blocked"] is False
    assert res["block_type"] is None
