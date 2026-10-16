import asyncio
import json
import os
import sys
import time
from typing import Dict, Any, List, Optional
from playwright.async_api import (
    async_playwright,
    Playwright,
    Browser,
    BrowserContext,
    Page,
    Response,
    Route,
)
from app.core.config import settings
from app.core.logger import browser_logger, error_logger


BROWSER_PROFILES = {
    "chrome": {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "headers": {
            "sec-ch-ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "accept-language": "en-US,en;q=0.9",
        },
    },
    "edge": {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0",
        "headers": {
            "sec-ch-ua": '"Chromium";v="124", "Microsoft Edge";v="124", "Not-A.Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "accept-language": "en-US,en;q=0.9",
        },
    },
    "brave": {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Brave/124",
        "headers": {
            "sec-ch-ua": '"Chromium";v="124", "Brave";v="124", "Not-A.Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "accept-language": "en-US,en;q=0.9",
        },
    },
    "opera": {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 OPR/110.0.0.0",
        "headers": {
            "sec-ch-ua": '"Chromium";v="124", "Opera GX";v="110", "Not-A.Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "accept-language": "en-US,en;q=0.9",
        },
    },
    "firefox": {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
        "headers": {
            "accept-language": "en-US,en;q=0.5",
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        },
    },
}


class BrowserManager:
    """Production-grade Playwright Async Browser Manager with pooling, multi-browser profiles (Chrome, Edge, Brave, Opera, Firefox),
    crash recovery, asset blocking, cookie storage, anti-bot captcha detection, retries, and health monitoring.
    """

    def __init__(self):
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._contexts: Dict[str, BrowserContext] = {}
        self._active_pages: Dict[str, Page] = {}
        self._is_initialized = False
        self._start_time = time.time()
        self._profiles_dir = os.path.join(os.getcwd(), "profiles")
        os.makedirs(self._profiles_dir, exist_ok=True)

    async def initialize(self) -> None:
        """Initialize Playwright and launch the Chromium browser engine instance."""
        if self._is_initialized and self._browser and self._browser.is_connected():
            return

        if sys.platform == "win32":
            try:
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            except Exception:
                pass

        browser_logger.info("Initializing Playwright Engine with Health Monitor & Recovery...")
        try:
            self._playwright = await async_playwright().start()

            proxy_config = None
            if settings.USE_PROXIES and settings.PROXY_LIST:
                proxy_config = {"server": settings.PROXY_LIST[0]}

            self._browser = await self._playwright.chromium.launch(
                headless=settings.HEADLESS,
                slow_mo=settings.SLOW_MO,
                proxy=proxy_config,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--disable-web-security",
                ],
            )
            self._browser.on("disconnected", self._handle_browser_crash)
            self._is_initialized = True
            browser_logger.info(
                f"Browser launched successfully (Headless: {settings.HEADLESS})"
            )
        except Exception as e:
            error_logger.error(f"Failed to initialize Playwright browser: {e}")
            raise e

    def _handle_browser_crash(self) -> None:
        """Automatic crash recovery callback when browser process disconnects unexpectedly."""
        browser_logger.error("ALERT: Playwright Browser crashed or disconnected! Triggering recovery reset...")
        self._is_initialized = False
        self._browser = None
        self._contexts.clear()
        self._active_pages.clear()

    async def ensure_healthy_browser(self) -> None:
        """Crash recovery health check: re-launches browser if disconnected."""
        if not self._is_initialized or not self._browser or not self._browser.is_connected():
            browser_logger.warning("Browser unhealthy or disconnected. Recovering...")
            await self.initialize()

    @staticmethod
    def detect_bot_interstitial(html: str, title: str = "", status_code: Optional[int] = None) -> Dict[str, Any]:
        """Detect whether a page response is intercepted by Cloudflare, Turnstile, reCAPTCHA,
        hCaptcha, PerimeterX, Datadome, or a 403/503 security block.
        """
        low_html = (html or "").lower()
        low_title = (title or "").lower()

        is_blocked = False
        block_type = None

        if any(k in low_html for k in [
            "challenges.cloudflare.com",
            "cf-turnstile",
            "cf-chl-",
            "cf-browser-verification",
            "cloudflare ray id",
            "attention required! | cloudflare",
        ]) or any(k in low_title for k in ["just a moment", "attention required! | cloudflare"]):
            is_blocked = True
            block_type = "cloudflare"
        elif any(k in low_html for k in ["hcaptcha", "recaptcha", "g-recaptcha", "verify you are human"]):
            is_blocked = True
            block_type = "captcha"
        elif any(k in low_html for k in ["perimeterx", "px-captcha", "datadome", "security check", "access denied"]) or (
            status_code == 403 and any(k in low_html for k in ["forbidden", "access denied", "blocked"])
        ):
            is_blocked = True
            block_type = "bot_shield"
        elif status_code in [403, 503] and ("forbidden" in low_title or "blocked" in low_title or "access denied" in low_title):
            is_blocked = True
            block_type = "http_security_block"

        return {
            "is_blocked": is_blocked,
            "block_type": block_type,
        }

    async def create_context(
        self,
        context_id: str = "default",
        profile_name: Optional[str] = None,
        browser_type: str = "chrome",
        user_agent: Optional[str] = None,
        block_assets: bool = False,
    ) -> BrowserContext:
        """Create or reuse a BrowserContext with profile persistence and multi-browser simulation support."""
        await self.ensure_healthy_browser()

        if context_id in self._contexts:
            return self._contexts[context_id]

        storage_state = None
        if profile_name:
            profile_file = os.path.join(self._profiles_dir, f"{profile_name}.json")
            if os.path.exists(profile_file):
                storage_state = profile_file
                browser_logger.info(f"Loading persistent profile state from {profile_file}")

        profile_config = BROWSER_PROFILES.get(browser_type.lower(), BROWSER_PROFILES["chrome"])
        selected_ua = user_agent or profile_config["user_agent"]
        extra_headers = profile_config.get("headers", {})

        context = await self._browser.new_context(
            user_agent=selected_ua,
            viewport={"width": 1920, "height": 1080},
            extra_http_headers=extra_headers,
            accept_downloads=True,
            storage_state=storage_state,
        )

        if block_assets:
            await context.route("**/*", self._asset_blocking_handler)

        self._contexts[context_id] = context
        return context

    async def save_profile(self, context_id: str, profile_name: str) -> str:
        """Save context state (cookies, local storage) into a named profile."""
        if context_id in self._contexts:
            profile_file = os.path.join(self._profiles_dir, f"{profile_name}.json")
            await self._contexts[context_id].storage_state(path=profile_file)
            browser_logger.info(f"Saved context '{context_id}' profile to {profile_file}")
            return profile_file
        return ""

    async def _asset_blocking_handler(self, route: Route) -> None:
        request = route.request
        if request.resource_type in ["image", "media", "font", "stylesheet"]:
            await route.abort()
        else:
            await route.continue_()

    async def create_tab(
        self,
        context_id: str = "default",
        tab_id: Optional[str] = None,
        browser_type: str = "chrome",
    ) -> Page:
        context = await self.create_context(context_id=context_id, browser_type=browser_type)
        page = await context.new_page()
        page.set_default_timeout(settings.BROWSER_TIMEOUT)

        assigned_tab_id = tab_id or f"{context_id}_tab_{int(time.time() * 1000)}"
        self._active_pages[assigned_tab_id] = page
        return page

    async def navigate_with_anti_bot_fallback(
        self,
        url: str,
        initial_browser: str = "chrome",
        alternate_browsers: Optional[List[str]] = None,
        wait_until: str = "domcontentloaded",
    ) -> Dict[str, Any]:
        """Attempt navigation with browser rotation and Captcha detection.
        If blocked by Cloudflare/Captcha, automatically rotates across alternative browser profiles (Edge, Brave, Opera, Firefox).
        """
        browsers_to_try = [initial_browser] + (alternate_browsers or ["edge", "brave", "opera", "firefox"])
        last_error = None

        for b_name in browsers_to_try:
            tab_id = f"nav_{b_name}_{int(time.time() * 1000)}"
            try:
                page = await self.create_tab(context_id=f"ctx_{b_name}", tab_id=tab_id, browser_type=b_name)
                res = await page.goto(url, wait_until=wait_until, timeout=settings.BROWSER_TIMEOUT)
                status_code = res.status if res else 200
                html_content = await page.content()
                page_title = await page.title()

                check = self.detect_bot_interstitial(html_content, page_title, status_code)
                if not check["is_blocked"]:
                    # Navigation succeeded without bot challenge!
                    return {
                        "success": True,
                        "page": page,
                        "tab_id": tab_id,
                        "html": html_content,
                        "title": page_title,
                        "browser_used": b_name,
                        "captcha_detected": False,
                    }

                browser_logger.warning(
                    f"Bot challenge ({check['block_type']}) detected using {b_name} on {url}. Rotating browser..."
                )
                await self.close_tab(tab_id)
            except Exception as nav_e:
                browser_logger.warning(f"Navigation error with {b_name} on {url}: {nav_e}")
                last_error = nav_e
                await self.close_tab(tab_id)

        # All direct browser attempts were intercepted or failed
        return {
            "success": False,
            "page": None,
            "tab_id": None,
            "html": None,
            "title": "",
            "browser_used": None,
            "captcha_detected": True,
            "reason": str(last_error) if last_error else "Captcha / Bot Challenge Interception",
        }

    async def navigate_with_retry(
        self,
        page: Page,
        url: str,
        max_retries: int = 3,
        wait_until: str = "domcontentloaded",
    ) -> Optional[Response]:
        attempt = 0
        while attempt < max_retries:
            attempt += 1
            try:
                response = await page.goto(
                    url, wait_until=wait_until, timeout=settings.BROWSER_TIMEOUT
                )
                return response
            except Exception as e:
                browser_logger.warning(
                    f"Navigation attempt {attempt} failed for {url}: {e}"
                )
                if attempt == max_retries:
                    error_logger.error(
                        f"Max retries reached. Failed to navigate to {url}"
                    )
                    await self.take_screenshot(
                        page, filename=f"nav_error_{int(time.time())}.png"
                    )
                    raise e
                await asyncio.sleep(2**attempt)

    async def take_screenshot(
        self, page: Page, filename: str = "screenshot.png"
    ) -> str:
        filepath = os.path.join(settings.SCREENSHOTS_DIR, filename)
        await page.screenshot(path=filepath, full_page=False)
        return filepath

    async def get_live_tab_snapshots(self) -> List[Dict[str, Any]]:
        """Retrieve live metadata and screenshot paths for all active open browser tabs."""
        snapshots = []
        for tab_id, page in list(self._active_pages.items()):
            try:
                if not page.is_closed():
                    title = await page.title()
                    url = page.url
                    screenshot_name = f"live_{tab_id}.png"
                    screenshot_path = await self.take_screenshot(page, filename=screenshot_name)
                    snapshots.append({
                        "tab_id": tab_id,
                        "title": title,
                        "url": url,
                        "screenshot_url": f"/screenshots/{screenshot_name}",
                    })
            except Exception:
                continue
        return snapshots

    async def get_health_status(self) -> Dict[str, Any]:
        """Browser health monitor stats."""
        is_alive = self._is_initialized and self._browser is not None and self._browser.is_connected()
        uptime_seconds = round(time.time() - self._start_time, 1)

        return {
            "status": "healthy" if is_alive else "unhealthy",
            "connected": is_alive,
            "uptime_seconds": uptime_seconds,
            "active_contexts_count": len(self._contexts),
            "active_tabs_count": len(self._active_pages),
            "headless": settings.HEADLESS,
        }

    async def close_tab(self, tab_id: str) -> None:
        if tab_id in self._active_pages:
            page = self._active_pages.pop(tab_id)
            if not page.is_closed():
                await page.close()

    async def close_context(self, context_id: str) -> None:
        if context_id in self._contexts:
            context = self._contexts.pop(context_id)
            await context.close()

    async def shutdown(self) -> None:
        for tab_id in list(self._active_pages.keys()):
            await self.close_tab(tab_id)
        for ctx_id in list(self._contexts.keys()):
            await self.close_context(ctx_id)

        if self._browser:
            await self._browser.close()
            self._browser = None

        if self._playwright:
            await self._playwright.stop()
            self._playwright = None

        self._is_initialized = False


browser_manager = BrowserManager()
