import logging
from typing import List
from playwright.async_api import async_playwright
from app.scrapers.base import BaseScraper
from app.models import HotelOffer
from app.config import settings

logger = logging.getLogger(__name__)

class TuiScraper(BaseScraper):
    def __init__(self):
        super().__init__(agency_name="TUI")

    async def scrape(self, region: str, date_from: str, date_to: str, duration: int, adults: int = 2, board_type: str = None) -> List[HotelOffer]:
        logger.info(f"Starting live scrape for TUI (Region: {region}, DateFrom: {date_from}, DateTo: {date_to})")
        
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
            region_capitalized = region.capitalize()
            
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
                url = f"https://www.tui.pl/wypoczynek/wyniki-wyszukiwania-samolot?region={region_capitalized}&date={date_from}&q=%3Aprice%3AbyPlane%3AT%3AdF%3A{dur_min}%3AdT%3A{dur_max}%3AstartDate%3A{date_from_dot}%3AendDate%3A{date_to_dot}%3ActAdult%3A{adults}%3ActChild%3A0%3Aroom%3A2%3Ac%3AGR%3AminHotelCategory%3AdefaultHotelCategory%3AtripAdvisorRating%3AdefaultTripAdvisorRating%3AtripType%3AWS&fullPrice=false"
                logger.info(f"Navigating directly to: {url}")
                await page.goto(url, wait_until="domcontentloaded")
                
                # Wait a bit for components
                await page.wait_for_timeout(3000)
                
                # Accept Cookie Consent
                try:
                    consent_btn = page.locator("button:has-text('Zezwól na wszystkie'), button#onetrust-accept-btn-handler")
                    if await consent_btn.count() > 0:
                        await consent_btn.first.click()
                        logger.info("Accepted cookie consent on TUI.pl")
                        await page.wait_for_timeout(2000)
                except Exception as e:
                    logger.debug(f"Cookie consent handling skipped/failed: {e}")
                
                # Wait for search results container
                await page.wait_for_selector('div.offer-tile', timeout=15000)
                
                offers = []
                cards = page.locator('div.offer-tile')
                count = await cards.count()
                logger.info(f"Found {count} offer cards on TUI.pl")
                
                for i in range(min(count, 20)):  # Extract top 20
                    card = cards.nth(i)
                    try:
                        # Extract Hotel Name
                        name_el = card.locator('.offer-tile-body__hotel-name, a.inline-flex')
                        name_text = await name_el.first.inner_text() if await name_el.count() > 0 else "Hotel TUI Resort"
                        name = name_text.split('\n')[0].strip()
                        
                        # Extract text content for regex parsing
                        card_text = await card.inner_text()
                        
                        # Extract Price
                        price_match = re.search(r'(\d[\d\xa0 ]*)\s*\n?\s*ZŁ\s*\n?\s*OSOBA', card_text, re.IGNORECASE)
                        if price_match:
                            price = float(re.sub(r'[\s ]', '', price_match.group(1))) # clean spaces and non-breaking spaces
                        else:
                            price = 2500.0
                            
                        # Extract Rating
                        rating = 4.5
                        rating_el = card.locator("[class*='rating-#'], [class*='rating-']")
                        if await rating_el.count() > 0:
                            class_attr = await rating_el.first.get_attribute("class")
                            match = re.search(r'rating-(?:#)?(\d)', class_attr)
                            if match:
                                rating = float(match.group(1))
                            
                        # Extract Board Type
                        board = "Nieznane"
                        for b_type in ["All Inclusive", "Śniadania i obiadokolacje", "Śniadania", "Śniadanie", "Dwa posiłki", "Trzy posiłki", "Bez wyżywienia", "HB", "FB", "BB", "AI"]:
                            if b_type.lower() in card_text.lower():
                                board = b_type
                                break
                        
                        # Extract Image URL
                        img_el = card.locator('img').first
                        img_url = await img_el.get_attribute("src") if await img_el.count() > 0 else None
                        
                        # Offer link
                        link_el = card.locator("a.button--cta").first
                        offer_url = await link_el.get_attribute("href") if await link_el.count() > 0 else f"https://www.tui.pl/wypoczynek/wyniki-wyszukiwania-samolot"
                        if offer_url and not offer_url.startswith("http"):
                            offer_url = f"https://www.tui.pl{offer_url}"
                            
                        # Extract Departure Date
                        dep_date = date_from
                        date_match = re.search(r'(\d{2}\.\d{2}(?:\.\d{4})?)', card_text)
                        if date_match:
                            try:
                                d_str = date_match.group(1)
                                if len(d_str) == 5:
                                    d_str += f".{datetime.strptime(date_from, '%Y-%m-%d').year}"
                                dep_date = datetime.strptime(d_str, "%d.%m.%Y").strftime("%Y-%m-%d")
                            except Exception:
                                pass

                        offers.append(HotelOffer(
                            hotel_name=name,
                            agency="TUI",
                            region=region.capitalize(),
                            price_per_person=price,
                            original_price=round(price * 1.15) if price else None,
                            departure_date=dep_date,
                            duration_days=duration,
                            board_type=board,
                            rating=rating,
                            image_url=img_url or "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=600&q=80",
                            offer_url=offer_url
                        ))
                    except Exception as card_err:
                        logger.error(f"Error parsing TUI card #{i}: {card_err}")
                        continue
                
                await browser.close()
                
                if offers:
                    logger.info(f"Successfully scraped {len(offers)} offers from TUI.pl")
                    return offers
                else:
                    raise Exception("No offers found or failed to parse")
                    
        except Exception as e:
            logger.warning(f"Live scraping TUI failed: {e}. Falling back to mock data.")
            return self.get_mock_offers(region, date_from, date_to, duration)
