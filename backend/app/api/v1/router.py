from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    scraper,
    jobs,
    leads,
    logs,
    browser,
    exports,
    search,
    extensions,
    auth,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["System Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Security & Authentication"])
api_router.include_router(scraper.router, prefix="/scraper", tags=["Browser & Scraper"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Scrape Jobs"])
api_router.include_router(leads.router, prefix="/leads", tags=["Leads"])
api_router.include_router(logs.router, prefix="/logs", tags=["Logs Viewer"])
api_router.include_router(browser.router, prefix="/browser", tags=["Live Browser"])
api_router.include_router(exports.router, prefix="/exports", tags=["Exports Engine"])
api_router.include_router(search.router, prefix="/search", tags=["Bulk Keyword Search"])
api_router.include_router(extensions.router, prefix="/extensions", tags=["Chrome Extensions & Profile Rotation"])

