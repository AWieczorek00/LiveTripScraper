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

    async def scrape(self, region: str, date: str, duration: int = 7, adults: int = 2) -> List[HotelOffer]:
        logger.info(f"Starting live scrape for Rainbow (Region: {region}, Date: {date})")
        
        try:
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
                
                # Navigate to Rainbow
                await page.goto("https://r.pl", wait_until="domcontentloaded")
                
                # 1. Accept Cookie Consent
                try:
                    consent_btn = page.locator("button:has-text('Zgadzam się'), button:has-text('Akceptuję'), button.agree-btn")
                    if await consent_btn.is_visible():
                        await consent_btn.click()
                        logger.info("Accepted cookie consent on r.pl")
                except Exception as e:
                    logger.debug(f"Cookie consent handling skipped/failed: {e}")
                
                # 2. Select Destination
                search_input = page.locator("input[placeholder*='kierunek'], div.wyszukiwarka__dokad")
                await search_input.first.click()
                
                input_field = page.locator("input[type='text']:focus, input.wyszukiwarka__input")
                await input_field.fill(region)
                await page.wait_for_timeout(1000)
                
                # Click the first autocomplete recommendation
                first_recommendation = page.locator("div.wyszukiwarka__sugestia, ul.sugestie li")
                if await first_recommendation.count() > 0:
                    await first_recommendation.first.click()
                    logger.info(f"Selected region '{region}' from Rainbow autocomplete suggestions")
                else:
                    await input_field.press("Enter")
                
                # 3. Submit Search
                submit_btn = page.locator("button.wyszukiwarka__szukaj, button:has-text('Szukaj')")
                await submit_btn.first.click()
                logger.info("Triggered search on r.pl, waiting for results...")
                
                # Wait for search results container
                await page.wait_for_selector("div.bloczek-karty, div.karta-produktu, div.hotel-card", timeout=12000)
                
                offers = []
                cards = page.locator("div.bloczek-karty, div.karta-produktu, div.hotel-card")
                count = await cards.count()
                logger.info(f"Found {count} raw offer cards on r.pl")
                
                for i in range(min(count, 5)):
                    card = cards.nth(i)
                    try:
                        # Extract Hotel Name
                        name_el = card.locator("span.bloczek-karty__nazwa, h3.title, div.nazwa-hotelu")
                        name = await name_el.inner_text() if await name_el.count() > 0 else "Hotel Rainbow Resort"
                        name = name.strip()
                        
                        # Extract Price
                        price_el = card.locator("span.cena, span.bloczek-karty__cena, div.price")
                        price_text = await price_el.inner_text() if await price_el.count() > 0 else "2800"
                        price = float("".join([c for c in price_text if c.isdigit()]))
                        
                        # Extract Rating
                        rating = 4.5
                        rating_el = card.locator("div.gwiazdki, div.stars, span.rating")
                        if await rating_el.count() > 0:
                            stars_text = await rating_el.inner_text() or ""
                            digits = [int(c) for c in stars_text if c.isdigit()]
                            if digits: rating = float(digits[0])
                        
                        # Extract Board Type
                        board_el = card.locator("span.wyzywienie, div.wyzywienie, span.board-type")
                        board = await board_el.inner_text() if await board_el.count() > 0 else "All Inclusive"
                        board = board.strip()
                        
                        # Extract Image URL
                        img_el = card.locator("img.bloczek-karty__zdjecie, img.offer-image, div.image img")
                        img_url = await img_el.first.get_attribute("src") if await img_el.count() > 0 else None
                        
                        # Offer link
                        link_el = card.locator("a.bloczek-karty__link, a.hotel-link, a")
                        offer_url = await link_el.first.get_attribute("href") if await link_el.count() > 0 else "https://r.pl"
                        if offer_url and not offer_url.startswith("http"):
                            offer_url = f"https://r.pl{offer_url}"
                            
                        offers.append(HotelOffer(
                            hotel_name=name,
                            agency="Rainbow",
                            region=region.capitalize(),
                            price_per_person=price,
                            original_price=round(price * 1.1) if price else None,
                            departure_date=date,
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
            return self.get_mock_offers(region, date, duration)
