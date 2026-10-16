from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.job import JobStatus


class JobBase(BaseModel):
    name: str
    target_url: str
    scraper_type: str = "generic"


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    name: str | None = None
    status: JobStatus | None = None
    total_leads: int | None = None
    error_message: str | None = None


class JobResponse(JobBase):
    id: int
    status: JobStatus
    total_leads: int
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
