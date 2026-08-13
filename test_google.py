import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import re

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, channel="msedge")
        context = await browser.new_context()
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        await page.goto("https://www.google.com/search?q=Evita+Elite+Grecja", wait_until="domcontentloaded")
        await asyncio.sleep(2)
        try:
            await page.locator('button:has-text("Zaakceptuj wszystko")').click(timeout=1000)
            await asyncio.sleep(1)
        except Exception:
            pass
        
        text = await page.locator("body").inner_text()
        print("TEXT LENGTH:", len(text))
        
        matches = re.findall(r'\b([1-5][.,]\d)(?:[^\d]+)?(\d[\d\s,.]*)\s*(?:opini[a-z]*|reviews|review|ocen)\b', text, re.IGNORECASE)
        print("REGEX MATCHES:", matches)
        await browser.close()

asyncio.run(main())
