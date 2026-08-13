import asyncio
from playwright.async_api import async_playwright
import urllib.parse
import re

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, channel="msedge")
        page = await browser.new_page()
        query = "Evita Elite Grecja"
        maps_search_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote_plus(query)}"
        print("URL:", maps_search_url)
        
        await page.goto(maps_search_url, wait_until="domcontentloaded")
        await asyncio.sleep(2)
        try:
            accept_btn = page.locator('button:has-text("Zaakceptuj wszystko"), button:has-text("Zaakceptuj"), form[action*="consent"] button')
            if await accept_btn.count() > 0:
                await accept_btn.first.click()
                await asyncio.sleep(2)
        except Exception as e:
            pass
        
        # Wait for title to appear
        await asyncio.sleep(2)
        title = await page.locator('h1').inner_text()
        print("FOUND TITLE:", title)
        
        text = await page.locator("body").inner_text()
        matches = re.findall(r'([1-5][.,]\d)\s*\(([\d\s]+)\)', text)
        print("MATCHES:", matches)
        await browser.close()

asyncio.run(main())
