import asyncio
import os
import sys

# Ensure backend directory is in python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import init_db
from app.core.logger import backend_logger, browser_logger, scraper_logger, error_logger
from app.extractors import EmailExtractor, PhoneExtractor, SocialExtractor, ContactPageFinder, SchemaParser
from app.analyzers import WebsiteAnalyzer, TechnologyDetector, PerformanceAnalyzer
from app.services.browser_manager import browser_manager
from app.scrapers.website_scraper import WebsiteScraper
from app.models.job import JobStatus


async def run_phase1_verification():
    print("=" * 60)
    print("      LEADHUNTER AI - PHASE 1 VERIFICATION SUITE")
    print("=" * 60)

    # 1. Test Database Initialization
    print("\n[1/5] Testing Async SQLite Database Table Creation...")
    await init_db()
    db_file = os.path.join(os.getcwd(), "leadhunter.db")
    assert os.path.exists(db_file), "Database file leadhunter.db was not created!"
    print("  --> DB initialized successfully: leadhunter.db exists.")

    # 2. Test Extractors
    print("\n[2/5] Testing Extractors Module...")
    sample_html = """
    <html>
      <head>
        <title>Acme Software Solutions - Web Development</title>
        <script type="application/ld+json">
        {
          "@context": "https://schema.org",
          "@type": "Organization",
          "name": "Acme Tech Solutions",
          "email": "contact@acmetech.com",
          "telephone": "+1-800-555-0199"
        }
        </script>
      </head>
      <body>
        <p>Email us at support@acmetech.com or info [at] acmetech [dot] com</p>
        <p>Call us at (800) 555-0199 or +1-212-555-0144</p>
        <a href="https://linkedin.com/company/acme-tech">LinkedIn</a>
        <a href="https://facebook.com/acmetech">Facebook</a>
        <a href="/contact-us">Contact Page</a>
      </body>
    </html>
    """
    emails = EmailExtractor.extract_emails(sample_html)
    phones = PhoneExtractor.extract_phones(sample_html)
    socials = SocialExtractor.extract_socials(sample_html)
    contacts = ContactPageFinder.find_contact_urls("https://acmetech.com", sample_html)
    schema = SchemaParser.parse_json_ld(sample_html)

    print(f"  --> Extracted Emails: {emails}")
    print(f"  --> Extracted Phones: {phones}")
    print(f"  --> Extracted Socials: {socials}")
    print(f"  --> Contact Pages: {contacts}")
    print(f"  --> Schema Data: {schema}")

    assert any(e in emails for e in ["contact@acmetech.com", "support@acmetech.com"])
    assert len(phones) > 0
    assert socials["linkedin"] == "https://linkedin.com/company/acme-tech"
    assert schema["name"] == "Acme Tech Solutions"

    # 3. Test Analyzers
    print("\n[3/5] Testing Analyzers Module...")
    tech = TechnologyDetector.detect_cms_and_tech("<html data-wf-page='123'><script src='cdn.shopify.com/theme.js'></script></html>")
    analysis = WebsiteAnalyzer.analyze_site(sample_html, "https://acmetech.com", load_time_ms=250.0)
    print(f"  --> Detected Tech: {tech}")
    print(f"  --> Website Analysis: Title='{analysis['title']}', Score={analysis['website_score']}, LeadScore={analysis['lead_score']}")

    # 4. Test Playwright BrowserManager & WebsiteScraper
    print("\n[4/5] Testing Playwright BrowserManager & WebsiteScraper...")
    await browser_manager.initialize()
    scraper = WebsiteScraper(browser_manager)

    results = await scraper.run("https://example.com")
    assert len(results) > 0, "WebsiteScraper returned 0 results for example.com!"
    lead = results[0]
    print("  --> Scraped Lead Result:")
    print(f"      Company: {lead['company_name']}")
    print(f"      Website: {lead['website']}")
    print(f"      Website Score: {lead['website_score']}")
    print(f"      Lead Score: {lead['lead_score']}")
    print(f"      Notes: {lead['notes']}")

    # 5. Test Multi-File Loggers
    print("\n[5/5] Testing Structured Multi-File Loggers...")
    logs_dir = os.path.join(os.getcwd(), "logs")
    log_files = ["backend.log", "browser.log", "scraper.log", "errors.log"]
    for log_name in log_files:
        log_path = os.path.join(logs_dir, log_name)
        assert os.path.exists(log_path), f"Log file {log_name} was not created!"
        size = os.path.getsize(log_path)
        print(f"  --> Log file '{log_name}' verified ({size} bytes)")

    # Teardown
    await browser_manager.shutdown()
    print("\n" + "=" * 60)
    print("   ALL PHASE 1 VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_phase1_verification())
