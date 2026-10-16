from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session
from app.models.job import ScrapeJob, JobStatus
from app.schemas.job import JobResponse
from app.search_providers import SEARCH_PROVIDER_REGISTRY
from app.services.bulk_search_runner import BulkSearchRunner
from app.services.search_cache import SearchCacheService

router = APIRouter()


class BulkSearchRequest(BaseModel):
    name: str | None = None
    keywords: List[str]
    provider: str = "google_maps"
    max_urls_per_keyword: int = 30
    bypass_cache: bool = False


class ClearCacheRequest(BaseModel):
    keyword: Optional[str] = None


@router.get("/providers")
async def list_search_providers():
    """List supported search provider plugins (google_maps, duckduckgo, bing, brave, google)."""
    return {"providers": list(SEARCH_PROVIDER_REGISTRY.keys())}


@router.post("/clear-cache")
async def clear_search_cache(req: Optional[ClearCacheRequest] = None):
    """Purge cached search queries to force live fresh discovery on subsequent searches."""
    kw = req.keyword if req else None
    deleted = await SearchCacheService.clear_cache(kw)
    return {"message": f"Successfully purged {deleted} cached search queries", "deleted_count": deleted}


@router.post("/bulk", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def run_bulk_search(
    req: BulkSearchRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_database_session),
):
    """Trigger background bulk keyword search and downstream website lead intelligence pipeline."""
    if not req.keywords:
        raise HTTPException(status_code=400, detail="Keywords list cannot be empty")

    if req.provider not in SEARCH_PROVIDER_REGISTRY:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid search provider '{req.provider}'. Allowed: {list(SEARCH_PROVIDER_REGISTRY.keys())}",
        )

    job_title = req.name or f"Bulk Search: {req.keywords[0]} (+{len(req.keywords)-1} more)"
    target_summary = ", ".join(req.keywords)

    job = ScrapeJob(
        name=job_title,
        target_url=target_summary,
        scraper_type=f"search_{req.provider}",
        status=JobStatus.QUEUED,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    # Dispatch to background bulk runner
    background_tasks.add_task(
        BulkSearchRunner.run_bulk_search_job,
        job.id,
        req.keywords,
        req.provider,
        req.max_urls_per_keyword,
        req.bypass_cache,
    )

    return job
