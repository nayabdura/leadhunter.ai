import asyncio
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import init_db, AsyncSessionLocal
from app.services.browser_manager import browser_manager
from app.validators import URLFilter
from app.analyzers import BusinessClassifier
from app.extractors import EmailConfidenceExtractor, AboutPageFinder
from app.services.search_cache import SearchCacheService
from app.search_providers import SearchProviderManager
from app.services.bulk_search_runner import BulkSearchRunner
from app.services.job_runner import JobRunner
from app.services.export_service import ExportService
from app.models.job import ScrapeJob, JobStatus
from app.models.lead import Lead


async def run_production_readiness_verification():
    print("=" * 75)
    print("      LEADHUNTER AI - FINAL PRODUCTION READINESS TEST SUITE")
    print("=" * 75)

    await init_db()

    # 1. Test URLFilter (Rejects Directories/Social/Gov/News; Accepts Business Sites)
    print("\n[1/6] Testing URLFilter Rules...")
    rejected_test = URLFilter.evaluate_url("https://www.angi.com/companylist")
    accepted_test = URLFilter.evaluate_url("https://www.bakerroofing.com")
    print(f"  --> angi.com Accepted: {rejected_test['is_acceptable']} (Reason: {rejected_test['reason']})")
    print(f"  --> bakerroofing.com Accepted: {accepted_test['is_acceptable']} (Reason: {accepted_test['reason']})")

    assert not rejected_test["is_acceptable"], "URLFilter failed to reject directory!"
    assert accepted_test["is_acceptable"], "URLFilter failed to accept business site!"

    # 2. Test Business Classifier & Email Confidence Extractor
    print("\n[2/6] Testing Business Classifier & Email Confidence Extractor...")
    sample_html = "<html><head><title>Houston Roofing Contractors & Repair Services</title></head><body><h1>Best Roofers</h1><p>We do shingles and gutter repair.</p></body></html>"
    biz = BusinessClassifier.classify_business(sample_html, "https://houstonroofing.com")
    email_eval = EmailConfidenceExtractor.evaluate_email_and_role("owner@houstonroofing.com", sample_html)

    print(f"  --> Category: {biz['business_category']} | Size: {biz['company_size']} | Country: {biz['country']}")
    print(f"  --> Email Confidence: {email_eval['confidence_score']}% | Role: {email_eval['contact_role']}")

    assert biz["business_category"] == "Roofing", "Category classification failed!"
    assert email_eval["confidence_score"] == 95.0, "Email confidence calculation failed!"

    # 3. Test Search Cache Service (24h Cache)
    print("\n[3/6] Testing 24h Search Cache Engine...")
    test_urls = ["https://houstonroofing.com", "https://austinhvac.com"]
    await SearchCacheService.save_cached_urls("Houston Roofer Test", "google", test_urls)
    cache_hit = await SearchCacheService.get_cached_urls("Houston Roofer Test")

    print(f"  --> Cache Hit Status: {cache_hit['cache_hit']}, Provider: {cache_hit['provider_used']}, URLs: {cache_hit['urls']}")
    assert cache_hit["cache_hit"] is True, "Search cache service failed!"

    # 4. Test SearchProviderManager Failover & Retries
    print("\n[4/6] Testing SearchProviderManager Failover Waterfall...")
    await browser_manager.initialize()
    provider_mgr = SearchProviderManager(browser_manager)
    search_res = await provider_mgr.search_with_failover("Miami Dentist", primary_provider="duckduckgo", max_results=3)
    print(f"  --> Failover Search Result: Provider Used: '{search_res['provider_used']}', URLs Extracted: {len(search_res['urls'])}")

    # 5. Test 15-Column Outreach CSV Exporter Schema
    print("\n[5/6] Testing 15-Column Direct Outreach CSV Exporter...")
    lead = Lead(
        company_name="Austin HVAC Services",
        website="https://austinhvac.com",
        email="owner@austinhvac.com",
        primary_email="owner@austinhvac.com",
        all_found_emails=["owner@austinhvac.com"],
        generated_emails=[],
        email_source="FOUND",
        email_confidence=100.0,
        mx_record_exists=True,
        phone="+15125550199",
        business_category="HVAC",
        company_size="Small",
        country="USA",
        lead_score=95.0,
        contact_opportunity_score=90.0,
        priority_level="Hot Lead 🔥",
        services_to_pitch=["AI Chatbot Implementation"],
        outreach_angle="I noticed your site lacks an after-hours booking assistant...",
        contact_page_found=True,
        contact_page_url="https://austinhvac.com/contact",
        linkedin="https://linkedin.com/company/austinhvac",
    )
    csv_output = ExportService.export_to_outreach_csv([lead])
    assert "Company,Website,Primary Email" in csv_output
    assert "owner@austinhvac.com" in csv_output
    print("  --> Outreach Platform CSV Exporter Schema verified successfully.")

    # 6. Test End-to-End Mode B Direct Crawl Pipeline
    print("\n[6/6] Testing End-to-End Pipeline (Mode B)...")
    async with AsyncSessionLocal() as db:
        job = ScrapeJob(
            name="Mode B Direct Crawl Test",
            target_url="https://example.com",
            scraper_type="website_scraper",
            status=JobStatus.QUEUED,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        job_id = job.id

    await JobRunner.run_scrape_job(job_id, ["https://example.com"])

    async with AsyncSessionLocal() as db:
        updated_job = await db.get(ScrapeJob, job_id)
        assert updated_job.status == JobStatus.COMPLETED
        print(f"  --> Job ID {job_id} Status: {updated_job.status}, Saved Leads: {updated_job.total_leads}")

    await browser_manager.shutdown()

    print("\n" + "=" * 75)
    print("   ALL PRODUCTION READINESS VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 75)


if __name__ == "__main__":
    asyncio.run(run_production_readiness_verification())
