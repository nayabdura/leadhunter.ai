from fastapi import APIRouter, Depends
from app.services.browser_manager import BrowserManager
from app.api.dependencies import get_browser_service

router = APIRouter()


@router.get("/health")
async def get_browser_health(
    browser_service: BrowserManager = Depends(get_browser_service),
):
    """Retrieve BrowserManager health status, connection state, active contexts, and uptime."""
    return await browser_service.get_health_status()


@router.get("/live")
async def get_live_browser_tabs(
    browser_service: BrowserManager = Depends(get_browser_service),
):
    """Get live active tabs metadata and screenshot snapshots for the frontend Live Browser view."""
    snapshots = await browser_service.get_live_tab_snapshots()
    health = await browser_service.get_health_status()
    return {
        "engine": health,
        "tabs": snapshots,
    }
