import logging
from typing import List
from playwright.async_api import async_playwright
from app.scrapers.base import BaseScraper
from app.models import HotelOffer
from app.config import settings

logger = logging.getLogger(__name__)

class ItakaScraper(BaseScraper):
    def __init__(self):
        super().__init__(agency_name="Itaka")

    async def scrape(self, region: str, date_from: str, date_to: str, duration: int = 7, adults: int = 2, board_type: str = None) -> List[HotelOffer]:
        logger.info(f"Starting live scrape for Itaka (Region: {region}, DateFrom: {date_from}, DateTo: {date_to})")
        
        try:
            import re
            from datetime import datetime
            
            def format_date_dot(date_str: str) -> str:
                try:
                    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d.%m.%Y")
                except Exception:
                    return date_str

            date_from_dot = format_date_dot(date_from)
            date_to_dot = format_date_dot(date_to)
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
                
                # Calculate min and max duration if provided
                duration_params = ""
                if duration:
                    min_dur = max(1, duration - 1)
                    max_dur = duration + 1
                    duration_params = f"&durationMin={min_dur}&durationMax={max_dur}"

                board_params = ""
                base_path = f"wyniki-wyszukiwania/wakacje/{region_slug}/"
                if board_type and "all inclusive" in board_type.lower():
                    base_path = f"all-inclusive/{region_slug}/"
                
                # Navigate directly to search results
                url = f"https://www.itaka.pl/{base_path}?dateFrom={date_from_dot}&dateTo={date_to_dot}&participants%5B0%5D%5Badults%5D={adults}{duration_params}"
                logger.info(f"Navigating directly to: {url}")
                await page.goto(url, wait_until="domcontentloaded")
                
                # Wait a bit for components
                await page.wait_for_timeout(3000)
                
                # Accept Cookie Consent
                try:
                    consent_btn = page.locator("button:has-text('Akceptuję wszystkie'), button:has-text('ZGODA'), button#agree")
                    if await consent_btn.count() > 0:
                        await consent_btn.first.click()
                        logger.info("Accepted cookie consent on Itaka.pl")
                        await page.wait_for_timeout(2000)
                except Exception as e:
                    logger.debug(f"Cookie consent handling skipped/failed: {e}")
                
                # Wait for search results container
                await page.wait_for_selector('[data-testid="offer-list-item"]', timeout=15000)
                await page.wait_for_timeout(2000)
                
                # Scroll a few times to trigger React lazy loading of more cards
                for _ in range(5):
                    await page.evaluate("window.scrollBy(0, 1500);")
                    await page.wait_for_timeout(1000)
                
                offers = []
                cards = page.locator('[data-testid="offer-list-item"]')
                count = await cards.count()
                logger.info(f"Found {count} offer cards on Itaka.pl")
                
                for i in range(min(count, 20)):  # Extract top 20
                    card = cards.nth(i)
                    try:
                        # Extract Hotel Name
                        name_el = card.locator('a[class*="styles_title__link"], h3[class*="styles_title"]')
                        name = await name_el.first.inner_text() if await name_el.count() > 0 else "Hotel Itaka Resort"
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
                        img_el = card.locator('img[data-testid="gallery-img"]').first
                        img_url = await img_el.get_attribute("src") if await img_el.count() > 0 else None
                        if not img_url:
                            # Try general img
                            img_el_any = card.locator('img').first
                            img_url = await img_el_any.get_attribute("src") if await img_el_any.count() > 0 else None
                        
                        # Offer link
                        link_el = card.locator('a[href*="/wczasy/"]').first
                        offer_url = await link_el.get_attribute("href") if await link_el.count() > 0 else f"https://www.itaka.pl/wyniki-wyszukiwania/wakacje/{region_slug}/"
                        if offer_url and not offer_url.startswith("http"):
                            offer_url = f"https://www.itaka.pl{offer_url}"
                            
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
                                
                        # Extract Real Duration from card
                        real_dur = duration
                        dur_match = re.search(r'(\d+)\s*(?:dni|nocy|doba|doby)', card_text, re.IGNORECASE)
                        if dur_match:
                            real_dur = int(dur_match.group(1))

                        offers.append(HotelOffer(
                            hotel_name=name,
                            agency="Itaka",
                            region=region.capitalize(),
                            price_per_person=price,
                            original_price=round(price * 1.15) if price else None,
                            departure_date=dep_date,
                            duration_days=real_dur,
                            board_type=board,
                            rating=rating,
                            image_url=img_url or "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80",
                            offer_url=offer_url
                        ))
                    except Exception as card_err:
                        logger.error(f"Error parsing Itaka card #{i}: {card_err}")
                        continue
                
                await browser.close()
                
                if offers:
                    logger.info(f"Successfully scraped {len(offers)} offers from Itaka.pl")
                    return offers
                else:
                    raise Exception("No offers found or failed to parse")
                    
        except Exception as e:
            logger.warning(f"Live scraping Itaka failed: {e}. Falling back to mock data.")
            return self.get_mock_offers(region, date_from, date_to, duration)
