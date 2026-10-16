import asyncio
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.services.browser_manager import browser_manager


async def debug_search():
    await browser_manager.initialize()
    page = await browser_manager.create_tab(context_id="debug", tab_id="debug_tab")

    print("[+] Debugging DuckDuckGo HTML search...")
    await page.goto("https://html.duckduckgo.com/html/?q=Austin+HVAC", wait_until="domcontentloaded")
    title = await page.title()
    content = await page.content()

    links = await page.eval_on_selector_all("a", "elements => elements.map(e => e.href)")
    print(f"  Page Title: {title}")
    print(f"  Total Anchors Found: {len(links)}")
    for l in links[:10]:
        print(f"    - {l}")

    await browser_manager.close_tab("debug_tab")
    await browser_manager.shutdown()


if __name__ == "__main__":
    asyncio.run(debug_search())
