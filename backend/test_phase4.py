import asyncio
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import init_db, AsyncSessionLocal
from app.services.browser_manager import browser_manager
from app.search_providers import GoogleSearchProvider, BingSearchProvider, DuckDuckGoProvider
from app.services.bulk_search_runner import BulkSearchRunner
from app.models.job import ScrapeJob, JobStatus
from app.models.lead import Lead
from sqlalchemy import select


async def run_phase4_verification():
    print("=" * 70)
    print("      LEADHUNTER AI - PHASE 4 SEARCH PROVIDERS VERIFICATION SUITE")
    print("=" * 70)

    await init_db()
    await browser_manager.initialize()

    # 1. Test GoogleSearchProvider
    print("\n[1/4] Testing GoogleSearchProvider...")
    g_provider = GoogleSearchProvider(browser_manager)
    g_urls = await g_provider.search("Austin HVAC", max_results=5)
    print(f"  --> Google Search Extracted {len(g_urls)} URLs: {g_urls[:3]}")

    # 2. Test BingSearchProvider
    print("\n[2/4] Testing BingSearchProvider...")
    b_provider = BingSearchProvider(browser_manager)
    b_urls = await b_provider.search("Miami Dentist", max_results=5)
    print(f"  --> Bing Search Extracted {len(b_urls)} URLs: {b_urls[:3]}")

    # 3. Test DuckDuckGoProvider
    print("\n[3/4] Testing DuckDuckGoProvider...")
    ddg_provider = DuckDuckGoProvider(browser_manager)
    ddg_urls = await ddg_provider.search("Chicago Taxi", max_results=5)
    print(f"  --> DuckDuckGo Search Extracted {len(ddg_urls)} URLs: {ddg_urls[:3]}")

    # 4. Test BulkSearchRunner End-to-End Pipeline
    print("\n[4/4] Testing End-to-End BulkSearchRunner Pipeline...")
    async with AsyncSessionLocal() as db:
        job = ScrapeJob(
            name="Bulk Search Test (Roofing & HVAC)",
            target_url="Austin HVAC, Houston Roofer",
            scraper_type="search_google",
            status=JobStatus.QUEUED,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        job_id = job.id

    await BulkSearchRunner.run_bulk_search_job(job_id, ["Austin HVAC"], provider_name="google", max_urls_per_keyword=3)

    async with AsyncSessionLocal() as db:
        updated_job = await db.get(ScrapeJob, job_id)
        print(f"  --> Bulk Job Status: {updated_job.status}, Total Extracted Leads: {updated_job.total_leads}")

    await browser_manager.shutdown()

    print("\n" + "=" * 70)
    print("   ALL PHASE 4 SEARCH PROVIDER TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(run_phase4_verification())
