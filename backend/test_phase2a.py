import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import init_db, AsyncSessionLocal
from app.validators import EmailValidator, WebsiteValidator, PhoneValidator, DuplicateChecker
from app.services.export_service import ExportService
from app.services.browser_manager import browser_manager
from app.services.job_runner import JobRunner
from app.models.job import ScrapeJob, JobStatus
from app.models.lead import Lead


async def run_phase2a_verification():
    print("=" * 60)
    print("      LEADHUNTER AI - PHASE 2A VERIFICATION SUITE")
    print("=" * 60)

    await init_db()

    # 1. Test Validators
    print("\n[1/4] Testing Validators Module...")
    e_val = EmailValidator.validate_email("user@mailinator.com")
    assert e_val["is_valid"] is False, "EmailValidator failed to catch disposable email!"

    e_val_valid = EmailValidator.validate_email("ceo@acmesolutions.com")
    assert e_val_valid["is_valid"] is True, "EmailValidator rejected valid email!"

    w_val = WebsiteValidator.validate_website("example.com")
    assert w_val["normalized_url"] == "https://example.com"

    p_val = PhoneValidator.validate_phone("+1 (800) 555-0199")
    assert p_val["is_valid"] is True

    print("  --> Email, Website, & Phone Validators verified successfully.")

    # 2. Test Deduplication
    print("\n[2/4] Testing DuplicateChecker Module...")
    async with AsyncSessionLocal() as db:
        dup = await DuplicateChecker.is_duplicate(db, email="nonexistent@domain.com")
        assert dup["is_duplicate"] is False, "DuplicateChecker reported false duplicate!"
    print("  --> DuplicateChecker database verification passed.")

    # 3. Test Export Engine
    print("\n[3/4] Testing Outreach & Standard Export Engine...")
    sample_lead = Lead(
        id=1,
        company_name="Acme Corp",
        website="https://acme.com",
        email="contact@acme.com",
        phone="+18005550199",
        cms="WordPress",
        website_score=85.0,
        lead_score=90.0,
    )
    outreach_csv = ExportService.export_to_outreach_csv([sample_lead])
    assert "Acme Corp" in outreach_csv and "contact@acme.com" in outreach_csv
    print("  --> Outreach CSV Export schema verified.")

    # 4. Test End-to-End JobRunner Website Scraping & Database Persistence
    print("\n[4/4] Testing End-to-End JobRunner & Live Browser Health...")
    await browser_manager.initialize()
    health = await browser_manager.get_health_status()
    assert health["connected"] is True, "Browser health report shows disconnected!"
    print(f"  --> Browser Health: Uptime={health['uptime_seconds']}s, Active Tabs={health['active_tabs_count']}")

    async with AsyncSessionLocal() as db:
        job = ScrapeJob(
            name="Phase 2A Test Run",
            target_url="https://example.com",
            scraper_type="website_scraper",
            status=JobStatus.QUEUED,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        job_id = job.id

    # Execute Job
    await JobRunner.run_scrape_job(job_id, ["https://example.com"])

    async with AsyncSessionLocal() as db:
        updated_job = await db.get(ScrapeJob, job_id)
        assert updated_job.status == JobStatus.COMPLETED, f"Job status is {updated_job.status}, expected COMPLETED!"
        print(f"  --> Scrape Job ID {job_id} status: {updated_job.status}, Extracted Leads count: {updated_job.total_leads}")

    await browser_manager.shutdown()
    print("\n" + "=" * 60)
    print("   ALL PHASE 2A VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_phase2a_verification())
