import asyncio
from typing import List, Dict, Any
from app.core.database import AsyncSessionLocal
from app.core.logger import scraper_logger, error_logger
from app.models.job import ScrapeJob, JobStatus
from app.services.browser_manager import browser_manager
from app.services.search_cache import SearchCacheService
from app.search_providers.provider_manager import SearchProviderManager
from app.validators import URLFilter
from app.services.job_runner import JobRunner


class BulkSearchRunner:
    """Production Bulk Keyword & Live Industry Search Runner with Automatic Query Variations,

    Search Engine Failover Waterfall, URL Filtering, Cache Management, and Database Persistence.
    """

    @staticmethod
    def generate_keyword_variations(industry: str, city: str, country: str = "USA") -> List[str]:
        """Generate diverse automatic search query variations dynamically."""
        ind = industry.strip()
        ct = city.strip()
        co = country.strip()

        return [
            f"{ind} in {ct} {co}",
            f"{ind} companies in {ct}",
            f"{ind} contractor {ct}",
            f"Best {ind.lower()} companies {ct}",
            f"Top rated {ind.lower()} {ct}",
            f"Commercial {ind.lower()} {ct}",
            f"Residential {ind.lower()} {ct}",
            f"{ind} repair and installation {ct}",
        ]

    @classmethod
    async def run_bulk_search_job(
        cls,
        job_id: int,
        keywords: List[str],
        provider_name: str = "google_maps",
        max_urls_per_keyword: int = 25,
        bypass_cache: bool = False,
    ) -> None:
        async with AsyncSessionLocal() as db:
            job = await db.get(ScrapeJob, job_id)
            if not job:
                error_logger.error(f"BulkSearchRunner: Job ID {job_id} not found.")
                return

            scraper_logger.info(
                f"BulkSearchRunner: Starting Job ID {job_id} for {len(keywords)} keyword(s) (Provider: {provider_name}, Bypass Cache: {bypass_cache})..."
            )
            job.status = JobStatus.RUNNING
            await db.commit()

            provider_manager = SearchProviderManager(browser_manager)
            all_accepted_urls: List[str] = []
            max_total_targets = max(max_urls_per_keyword, 25)

            try:
                for kw in keywords:
                    if len(all_accepted_urls) >= max_total_targets:
                        break

                    kw_clean = kw.strip()
                    if not kw_clean:
                        continue

                    # 1. Check Search Cache (Bypass if requested)
                    cache_res = await SearchCacheService.get_cached_urls(kw_clean, bypass_cache=bypass_cache)
                    raw_urls: List[str] = []
                    active_provider = provider_name
                    cache_status = "CACHE_HIT"

                    if cache_res:
                        raw_urls = cache_res["urls"]
                        active_provider = cache_res["provider_used"]
                    else:
                        cache_status = "LIVE_FETCH"
                        # Live Search with Automatic Provider Failover Waterfall
                        search_res = await provider_manager.search_with_failover(
                            kw_clean, primary_provider=provider_name, max_results=max_urls_per_keyword
                        )
                        raw_urls = search_res["urls"]
                        active_provider = search_res["provider_used"]

                        if raw_urls:
                            await SearchCacheService.save_cached_urls(kw_clean, active_provider, raw_urls)

                    # 2. Apply URL Filter Engine
                    accepted_for_kw: List[str] = []
                    rejected_for_kw: List[Dict[str, str]] = []

                    for raw_url in raw_urls:
                        eval_res = URLFilter.evaluate_url(raw_url)
                        if eval_res["is_acceptable"]:
                            if raw_url not in accepted_for_kw and raw_url not in all_accepted_urls:
                                accepted_for_kw.append(raw_url)
                                all_accepted_urls.append(raw_url)
                        else:
                            rejected_for_kw.append({
                                "url": raw_url,
                                "reason": eval_res["reason"]
                            })

                    # 3. Log Search Debug Breakdown
                    scraper_logger.info("=" * 65)
                    scraper_logger.info(f" SEARCH DEBUG MODE REPORT | Query: '{kw_clean}'")
                    scraper_logger.info("=" * 65)
                    scraper_logger.info(f" Active Provider Used : {active_provider}")
                    scraper_logger.info(f" Cache Status         : {cache_status}")
                    scraper_logger.info(f" Raw URLs Discovered  : {len(raw_urls)}")
                    scraper_logger.info(f" URLs Rejected        : {len(rejected_for_kw)}")
                    scraper_logger.info(f" URLs Accepted (New)  : {len(accepted_for_kw)}")
                    scraper_logger.info(f" Total Unique Targets : {len(all_accepted_urls)} / {max_total_targets}")
                    scraper_logger.info("=" * 65)

                targets_to_crawl = all_accepted_urls[:max_total_targets]

                # Update job target URL list
                job.target_url = ",".join(targets_to_crawl)
                await db.commit()

                # 4. Dispatch qualified business URLs to Website Scraper Engine
                if targets_to_crawl:
                    scraper_logger.info(
                        f"BulkSearchRunner: Dispatching {len(targets_to_crawl)} real business URLs to crawler..."
                    )
                    await JobRunner.run_scrape_job(job_id, targets_to_crawl)
                else:
                    job.status = JobStatus.COMPLETED
                    job.total_leads = 0
                    await db.commit()
                    scraper_logger.info(f"BulkSearchRunner: 0 business URLs accepted for keywords {keywords}.")

            except Exception as e:
                await db.rollback()
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                await db.commit()
                error_logger.error(f"BulkSearchRunner: Job ID {job_id} FAILED with error: {e}")
