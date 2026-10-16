import asyncio
import os
import sys

# Set UTF-8 encoding for Windows console output
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import init_db, AsyncSessionLocal
from app.analyzers import SEOAnalyzer, OpportunityDetector, SalesIntelligenceEngine
from app.services.export_service import ExportService
from app.services.browser_manager import browser_manager
from app.services.job_runner import JobRunner
from app.models.job import ScrapeJob, JobStatus
from app.models.lead import Lead


async def run_phase3_verification():
    print("=" * 60)
    print("      LEADHUNTER AI - PHASE 3 VERIFICATION SUITE")
    print("=" * 60)

    await init_db()

    # 1. Test SEO Analyzer
    print("\n[1/4] Testing SEO Analyzer Module...")
    sample_html = "<html><head><title>Test Title</title></head><body><h1>Heading</h1></body></html>"
    seo = SEOAnalyzer.analyze_seo(sample_html, "https://test.com")
    print(f"  --> SEO Score: {seo['seo_score']} (Issues: {seo['issues']})")
    assert seo["seo_score"] > 0, "SEO score check failed!"

    # 2. Test Opportunity Detector & Sales Intelligence Engine
    print("\n[2/4] Testing Opportunity Detector & Sales Intelligence Engine...")
    opps = OpportunityDetector.detect_opportunities(sample_html, emails_found=True, phones_found=True)
    print(f"  --> Detected Opportunities: {opps['opportunities']}")

    sales_intel = SalesIntelligenceEngine.generate_intelligence(
        company_name="Acme Plumbing",
        website="https://acmeplumbing.com",
        cms="WordPress",
        has_email=True,
        has_phone=True,
        has_linkedin=True,
        contact_page_found=True,
        opp_data=opps,
        seo_score=65.0,
        website_score=75.0,
    )
    print(f"  --> Priority Level: {sales_intel['priority_level']}")
    print(f"  --> Numeric Score: {sales_intel['numeric_score']}/100")
    print(f"  --> Outreach Hook: '{sales_intel['outreach_angle']}'")
    print(f"  --> Recommended Services: {sales_intel['services_to_pitch']}")

    assert sales_intel["numeric_score"] >= 85, "Priority score calculation error!"
    assert "Hot Lead" in sales_intel["priority_level"]

    # 3. Test Direct Outreach CSV Export Schema
    print("\n[3/4] Testing Direct Outreach CSV Exporter Schema...")
    lead = Lead(
        company_name="Acme Plumbing",
        website="https://acmeplumbing.com",
        email="contact@acmeplumbing.com",
        phone="+18005550199",
        industry="Plumbing",
        priority_level="Hot Lead 🔥",
        lead_score=92.0,
        services_to_pitch=["AI Chatbot Implementation", "Automated Booking System"],
        outreach_angle="I noticed your website lacks an after-hours chat assistant...",
        contact_page_found=True,
        contact_page_url="https://acmeplumbing.com/contact",
        linkedin="https://linkedin.com/company/acme",
    )

    outreach_csv = ExportService.export_to_outreach_csv([lead])
    assert "Company,Website,Primary Email,Phone,Industry" in outreach_csv
    assert "Hot Lead 🔥" in outreach_csv
    print("  --> Direct Outreach CSV format verified successfully.")

    # 4. Test End-to-End Job Execution
    print("\n[4/4] Testing End-to-End Scraper Pipeline with Sales Intelligence...")
    await browser_manager.initialize()

    async with AsyncSessionLocal() as db:
        job = ScrapeJob(
            name="HVAC Leads Batch 1",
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
        print(f"  --> Scrape Job ID {job_id} status: {updated_job.status}, Extracted Leads count: {updated_job.total_leads}")

    await browser_manager.shutdown()
    print("\n" + "=" * 60)
    print("   ALL PHASE 3 VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_phase3_verification())
