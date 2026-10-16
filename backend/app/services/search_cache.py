import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import select, delete
from app.core.database import AsyncSessionLocal
from app.core.logger import scraper_logger
from app.models.search_cache import SearchCache

CACHE_EXPIRATION_HOURS = 6


class SearchCacheService:
    """Service managing keyword search result caching with bypass, expiration, and manual cache purging."""

    @staticmethod
    async def get_cached_urls(keyword: str, bypass_cache: bool = False) -> Optional[Dict[str, Any]]:
        if bypass_cache:
            scraper_logger.info(f"SearchCache: BYPASS_CACHE requested for '{keyword}'. Performing live fetch.")
            return None

        clean_kw = keyword.strip().lower()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(SearchCache).where(SearchCache.keyword == clean_kw))
            entry = res.scalars().first()

            if entry:
                age = datetime.datetime.utcnow() - entry.created_at
                if age.total_seconds() < (CACHE_EXPIRATION_HOURS * 3600):
                    scraper_logger.info(
                        f"SearchCache: CACHE_HIT for keyword '{keyword}' (Provider: {entry.provider_used}, {len(entry.urls_json)} URLs)"
                    )
                    return {
                        "urls": entry.urls_json,
                        "provider_used": entry.provider_used,
                        "cache_hit": True,
                    }
                else:
                    scraper_logger.info(f"SearchCache: CACHE_EXPIRED for keyword '{keyword}' ({age.total_seconds() / 3600:.1f}h old).")
        return None

    @staticmethod
    async def save_cached_urls(keyword: str, provider_name: str, urls: List[str]) -> None:
        clean_kw = keyword.strip().lower()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(SearchCache).where(SearchCache.keyword == clean_kw))
            entry = res.scalars().first()

            if entry:
                entry.provider_used = provider_name
                entry.urls_json = urls
                entry.created_at = datetime.datetime.utcnow()
            else:
                entry = SearchCache(
                    keyword=clean_kw,
                    provider_used=provider_name,
                    urls_json=urls,
                )
                db.add(entry)

            await db.commit()
            scraper_logger.info(f"SearchCache: Saved {len(urls)} URLs to cache for keyword '{keyword}'.")

    @staticmethod
    async def clear_cache(keyword: Optional[str] = None) -> int:
        """Purge cached search records for a single keyword or entire cache table."""
        async with AsyncSessionLocal() as db:
            if keyword:
                clean_kw = keyword.strip().lower()
                res = await db.execute(delete(SearchCache).where(SearchCache.keyword == clean_kw))
            else:
                res = await db.execute(delete(SearchCache))
            await db.commit()
            deleted_count = res.rowcount or 0
            scraper_logger.info(f"SearchCache: Purged {deleted_count} cache entries (Keyword: {keyword or 'ALL'}).")
            return deleted_count
