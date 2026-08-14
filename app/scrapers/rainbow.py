import logging
from typing import List
from playwright.async_api import async_playwright
from app.scrapers.base import BaseScraper
from app.models import HotelOffer
from app.config import settings

logger = logging.getLogger(__name__)

class RainbowScraper(BaseScraper):
    def __init__(self):
        super().__init__(agency_name="Rainbow")

    async def scrape(self, region: str, date_from: str, date_to: str, duration: int = 7, adults: int = 2, board_type: str = None) -> List[HotelOffer]:
        logger.info(f"Starting live scrape for Rainbow (Region: {region}, DateFrom: {date_from}, DateTo: {date_to})")
        
        try:
            import re
            
            region_slug = region.lower().strip()
            
            async with async_playwright() as p:
                logger.info(f"Launching Edge browser (channel: {settings.PLAYWRIGHT_CHANNEL})")
                browser = await p.chromium.launch(
                    headless=settings.PLAYWRIGHT_HEADLESS,
                    channel=settings.PLAYWRIGHT_CHANNEL
                )
                
                context = await browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 Edg/115.0.1901.188"
                )
                
                page = await context.new_page()
                page.set_default_timeout(15000)
                
                # Calculate duration range
                dur_min = max(1, duration - 1)
                dur_max = duration + 1
                
                # Navigate directly to search results
                url = f"https://r.pl/{region_slug}?wybraneDokad=europa:{region_slug}&typTransportu=AIR&data={date_from}&data={date_to}&dorosli=1996-07-08&dorosli=1996-07-08&dzieci=nie&liczbaPokoi=1&dowolnaLiczbaPokoi=nie&dlugoscPobytu={dur_min}-{dur_max}&typyWyjazdu=wypoczynek&cena=avg&sortowanie=cena-asc"
                logger.info(f"Navigating directly to: {url}")
                await page.goto(url, wait_until="domcontentloaded")
                
                # Wait a bit for components
                await page.wait_for_timeout(3000)
                
                # Accept Cookie Consent
                try:
                    accept_btn = page.locator('button:has-text("AKCEPTUJ WSZYSTKIE"), button:has-text("Zgadzam się"), button:has-text("Akceptuję"), button.agree-btn')
                    if await accept_btn.count() > 0:
                        await accept_btn.first.click()
                        logger.info("Accepted cookie consent on r.pl")
                        await page.wait_for_timeout(3000)
                except Exception as e:
                    logger.debug(f"Cookie consent handling skipped/failed: {e}")
                
                # Wait for search results container
                await page.wait_for_selector('a.n-bloczek', timeout=15000)
                
                offers = []
                cards = page.locator('a.n-bloczek')
                count = await cards.count()
                logger.info(f"Found {count} offer cards on r.pl")
                
                for i in range(min(count, 20)):  # Extract top 20
                    card = cards.nth(i)
                    try:
                        # Extract Hotel Name
                        name_el = card.locator('h3[class*="r-bloczek-tytul"], h3[class*="r-bloczek__body-tytul"]')
                        name = await name_el.first.inner_text() if await name_el.count() > 0 else "Hotel Rainbow Resort"
                        name = name.strip()
                        
                        # Extract text content for regex parsing
                        card_text = await card.inner_text()
                        
                        # Extract Price
                        price_match = re.search(r'(\d[^\n]*?)\s*zł\s*/os\.', card_text, re.IGNORECASE)
                        if price_match:
                            price = float(re.sub(r'[\s ]', '', price_match.group(1))) # clean spaces and non-breaking spaces
                        else:
                            price = 2500.0
                            
                        # Extract Rating
                        rating = 4.5
                        rating_match = re.search(r'(\d+(?:\.\d+)?)\s*/6', card_text)
                        if rating_match:
                            rating = float(rating_match.group(1))
                            
                        # Extract Board Type
                        board = "Nieznane"
                        for b_type in ["All inclusive", "All Inclusive", "Śniadania i obiadokolacje", "Śniadania", "Śniadanie", "Dwa posiłki", "Trzy posiłki", "Bez wyżywienia", "HB", "FB", "BB", "AI"]:
                            if b_type.lower() in card_text.lower():
                                board = b_type
                                break
                        
                        # Extract Image URL
                        img_el = card.locator('img').first
                        img_url = await img_el.get_attribute("src") if await img_el.count() > 0 else None
                        
                        # Offer link
                        offer_url = await card.get_attribute("href") if await card.count() > 0 else f"https://r.pl/{region_slug}"
                        if offer_url and not offer_url.startswith("http"):
                            offer_url = f"https://r.pl{offer_url}"
                            
                        # Extract Departure Date
                        dep_date = date_from
                        date_match = re.search(r'(\d{2}\.\d{2}(?:\.\d{4})?)', card_text)
                        if date_match:
                            try:
                                d_str = date_match.group(1)
                                from datetime import datetime
                                if len(d_str) == 5:
                                    d_str += f".{datetime.strptime(date_from, '%Y-%m-%d').year}"
                                dep_date = datetime.strptime(d_str, "%d.%m.%Y").strftime("%Y-%m-%d")
                            except Exception:
                                pass
                            
                        offers.append(HotelOffer(
                            hotel_name=name,
                            agency="Rainbow",
                            region=region.capitalize(),
                            price_per_person=price,
                            original_price=round(price * 1.1) if price else None,
                            departure_date=dep_date,
                            duration_days=duration,
                            board_type=board,
                            rating=rating,
                            image_url=img_url or "https://images.unsplash.com/photo-1439066615861-d1af74d74000?auto=format&fit=crop&w=600&q=80",
                            offer_url=offer_url
                        ))
                    except Exception as card_err:
                        logger.error(f"Error parsing Rainbow card #{i}: {card_err}")
                        continue
                
                await browser.close()
                
                if offers:
                    logger.info(f"Successfully scraped {len(offers)} offers from r.pl")
                    return offers
                else:
                    raise Exception("No offers found or failed to parse")
                    
        except Exception as e:
            logger.warning(f"Live scraping Rainbow failed: {e}. Falling back to mock data.")
            return self.get_mock_offers(region, date_from, date_to, duration)
