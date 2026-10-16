from fastapi import APIRouter, Depends
from app.services.browser_manager import BrowserManager
from app.api.dependencies import get_browser_service
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check(
    browser_service: BrowserManager = Depends(get_browser_service),
):
    """System health check and Playwright browser initialization verification."""
    browser_ready = browser_service._is_initialized

    return {
        "status": "online",
        "app_name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "browser_engine": {
            "initialized": browser_ready,
            "headless": settings.HEADLESS,
        },
    }
