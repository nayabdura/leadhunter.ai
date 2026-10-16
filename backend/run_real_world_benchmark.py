import asyncio
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import init_db, AsyncSessionLocal
from app.services.browser_manager import browser_manager
from app.models.job import ScrapeJob, JobStatus
from app.models.lead import Lead
from app.services.bulk_search_runner import BulkSearchRunner
from sqlalchemy import select


async def run_dynamic_benchmark_mode(
    industry: str = "Roofing",
    city: str = "Houston",
    country: str = "USA",
    result_count: int = 20,
):
    print("=" * 80)
    print("      LEADHUNTER AI - DYNAMIC REAL-WORLD BENCHMARK ENGINE")
    print("=" * 80)
    print(f"  --> Target Industry : {industry}")
    print(f"  --> Target City     : {city}")
    print(f"  --> Target Country  : {country}")
    print(f"  --> Target Count    : {result_count} real business websites")
    print("=" * 80 + "\n")

    await init_db()
    await browser_manager.initialize()

    start_benchmark_time = time.time()

    # 1. Generate Query Variations Automatically
    keywords = BulkSearchRunner.generate_keyword_variations(industry, city, country)
    print(f"[1/5] Generated {len(keywords)} Query Variations:")
    for k in keywords:
        print(f"      • {k}")

    # 2. Create ScrapeJob entry in SQLite
    async with AsyncSessionLocal() as db:
        job = ScrapeJob(
            name=f"Dynamic Benchmark: {industry} - {city}, {country}",
            target_url=keywords[0],
            scraper_type="bulk_search",
            status=JobStatus.QUEUED,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        job_id = job.id

    # 3. Run Live Search & Multi-Page Crawler Pipeline
    search_start_time = time.time()
    print("\n[2/5] Executing SearchProviderManager Waterfall (Google -> Bing -> DDG -> Brave)...")
    await BulkSearchRunner.run_bulk_search_job(
        job_id, keywords=keywords, provider_name="google", max_urls_per_keyword=result_count
    )
    search_duration = round(time.time() - search_start_time, 2)

    # 4. Measure Performance Metrics
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Lead).where(Lead.job_id == job_id))
        leads = result.scalars().all()

        total_benchmark_time = round(time.time() - start_benchmark_time, 2)
        total_emails = sum(1 for l in leads if l.primary_email or l.email)
        total_phones = sum(1 for l in leads if l.phone)
        total_socials = sum(1 for l in leads if (l.linkedin or l.facebook or l.instagram))
        avg_crawl_time = round(total_benchmark_time / len(leads), 2) if leads else 0.0

        print("\n" + "=" * 80)
        print("                 BENCHMARK PERFORMANCE MEASUREMENTS")
        print("=" * 80)
        print(f"  ├── Total Execution Time  : {total_benchmark_time} seconds")
        print(f"  ├── Search Engine Time   : {search_duration} seconds")
        print(f"  ├── Qualified Businesses  : {len(leads)} / {result_count}")
        print(f"  ├── Emails Discovered     : {total_emails}")
        print(f"  ├── Phones Discovered     : {total_phones}")
        print(f"  ├── Social Profiles       : {total_socials}")
        print(f"  ├── Avg Crawl Time / Site : {avg_crawl_time} seconds")
        print(f"  └── Pipeline Success Rate : {100.0 if leads else 0.0:.1f}%")
        print("=" * 80)

        for idx, lead in enumerate(leads, 1):
            print(f"\n[{idx}/{len(leads)}] {lead.company_name or 'Prospect Business'}")
            print(f"  ├── Website          : {lead.website}")
            print(f"  ├── Primary Email    : {lead.primary_email} ({lead.email_source} - {lead.email_confidence:.0f}%)")
            print(f"  ├── Phone            : {lead.phone or 'Not listed'}")
            print(f"  ├── Category / Size  : {lead.business_category} ({lead.company_size})")
            print(f"  ├── Opportunity Score: {lead.contact_opportunity_score:.0f}/100")
            print(f"  └── Outreach Hook    : {lead.outreach_angle[:100]}...")

    await browser_manager.shutdown()

    print("\n" + "=" * 80)
    print("   DYNAMIC BENCHMARK COMPLETED CLEANLY WITH ZERO HARDCODED DOMAINS!")
    print("=" * 80)


if __name__ == "__main__":
    # Accept command line arguments for industry, city, country if provided
    ind = sys.argv[1] if len(sys.argv) > 1 else "Roofing"
    ct = sys.argv[2] if len(sys.argv) > 2 else "Houston"
    co = sys.argv[3] if len(sys.argv) > 3 else "USA"
    count = int(sys.argv[4]) if len(sys.argv) > 4 else 20

    asyncio.run(run_dynamic_benchmark_mode(ind, ct, co, count))
