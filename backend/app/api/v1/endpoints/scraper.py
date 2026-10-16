import time
from fastapi import APIRouter, Depends, HTTPException, Query
from app.services.browser_manager import BrowserManager
from app.api.dependencies import get_browser_service
from app.scrapers import SCRAPER_REGISTRY, WebsiteScraper

router = APIRouter()


@router.post("/test-browser")
async def test_browser(
    url: str = Query("https://example.com", description="URL to test navigate with Playwright"),
    browser_service: BrowserManager = Depends(get_browser_service),
):
    """Test browser lifecycle, tab creation, and basic navigation."""
    tab_id = f"test_tab_{int(time.time())}"
    try:
        page = await browser_service.create_tab(context_id="test_ctx", tab_id=tab_id)
        response = await browser_service.navigate_with_retry(page, url)
        title = await page.title()
        screenshot_path = await browser_service.take_screenshot(
            page, filename=f"test_{int(time.time())}.png"
        )
        return {
            "status": "success",
            "url": url,
            "title": title,
            "http_status": response.status if response else None,
            "screenshot": screenshot_path,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Browser test failed: {str(e)}")
    finally:
        await browser_service.close_tab(tab_id)


@router.get("/plugins")
async def list_scraper_plugins():
    """List available scraper plugins."""
    return {"plugins": list(SCRAPER_REGISTRY.keys())}
