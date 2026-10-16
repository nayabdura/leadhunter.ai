from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.dependencies import get_database_session
from app.models.job import ScrapeJob, JobStatus
from app.schemas.job import JobCreate, JobResponse, JobUpdate
from app.services.job_runner import JobRunner
from app.services.bulk_search_runner import BulkSearchRunner

router = APIRouter()


class IndustrySearchRequest(BaseModel):
    industry: str
    city: str
    country: str = "USA"
    provider: str = "google_maps"
    max_results: int = 25
    bypass_cache: bool = True
    custom_keywords: Optional[List[str]] = None


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_in: JobCreate,
    db: AsyncSession = Depends(get_database_session),
):
    """Create a new scrape job."""
    job = ScrapeJob(
        name=job_in.name,
        target_url=job_in.target_url,
        scraper_type=job_in.scraper_type,
        status=JobStatus.QUEUED,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


@router.post("/industry-search", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def start_industry_search(
    request: IndustrySearchRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_database_session),
):
    """Start Live Industry Search with City & Country parameters, generating query variations automatically."""
    if request.custom_keywords and len(request.custom_keywords) > 0:
        keywords = request.custom_keywords
    else:
        keywords = BulkSearchRunner.generate_keyword_variations(
            request.industry, request.city, request.country
        )
    primary_query = keywords[0]
    job_name = f"Live Industry Search: {request.industry} - {request.city}, {request.country}"

    job = ScrapeJob(
        name=job_name,
        target_url=primary_query,
        scraper_type=f"bulk_search_{request.provider}",
        status=JobStatus.RUNNING,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    background_tasks.add_task(
        BulkSearchRunner.run_bulk_search_job,
        job.id,
        keywords,
        request.provider,
        request.max_results,
        request.bypass_cache,
    )

    return job


@router.post("/{job_id}/start", response_model=JobResponse)
async def start_job(
    job_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_database_session),
):
    """Trigger background execution of a scrape job."""
    job = await db.get(ScrapeJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.status == JobStatus.RUNNING:
        raise HTTPException(status_code=400, detail="Job is already running")

    urls = [u.strip() for u in job.target_url.replace("\n", ",").split(",") if u.strip()]
    background_tasks.add_task(JobRunner.run_scrape_job, job_id, urls)

    job.status = JobStatus.RUNNING
    await db.commit()
    await db.refresh(job)
    return job


@router.get("/", response_model=List[JobResponse])
async def list_jobs(
    db: AsyncSession = Depends(get_database_session),
    skip: int = 0,
    limit: int = 100,
):
    """List all scrape jobs."""
    result = await db.execute(
        select(ScrapeJob).order_by(ScrapeJob.created_at.desc()).offset(skip).limit(limit)
    )
    return result.scalars().all()


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    db: AsyncSession = Depends(get_database_session),
):
    """Get job details by ID."""
    job = await db.get(ScrapeJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.patch("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: int,
    job_in: JobUpdate,
    db: AsyncSession = Depends(get_database_session),
):
    """Update job status or fields."""
    job = await db.get(ScrapeJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    update_data = job_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job, field, value)

    await db.commit()
    await db.refresh(job)
    return job
