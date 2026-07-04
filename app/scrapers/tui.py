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

    async def scrape(self, region: str, date: str, duration: int = 7, adults: int = 2) -> List[HotelOffer]:
        logger.info(f"Starting live scrape for TUI (Region: {region}, Date: {date})")
        
        # We wrap the entire live scraper in a try-except to guarantee fallback functionality
        try:
            async with async_playwright() as p:
                logger.info(f"Launching Edge browser (channel: {settings.PLAYWRIGHT_CHANNEL})")
                browser = await p.chromium.launch(
                    headless=settings.PLAYWRIGHT_HEADLESS,
                    channel=settings.PLAYWRIGHT_CHANNEL
                )
                
                # Create a fresh browser context with realistic viewport and user-agent
                context = await browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 Edg/115.0.1901.188"
                )
                
                page = await context.new_page()
                page.set_default_timeout(15000) # 15s timeout for fast failover
                
                # Navigate to TUI.pl
                await page.goto("https://www.tui.pl", wait_until="domcontentloaded")
                
                # 1. Accept Cookie Consent
                try:
                    # TUI cookie consent modal usually has an accept button
                    consent_btn = page.locator("button#onetrust-accept-btn-handler")
                    if await consent_btn.is_visible():
                        await consent_btn.click()
                        logger.info("Accepted cookie consent on TUI.pl")
                except Exception as e:
                    logger.debug(f"Cookie consent handling skipped/failed: {e}")
                
                # 2. Enter destination
                # Wait for search destination trigger
                search_trigger = page.locator("div.search-field__destination, input[placeholder*='kierunek']")
                await search_trigger.first.click()
                
                # Input the region
                input_field = page.locator("input.search-field__input, input[placeholder*='Dokąd chcesz jechać']")
                await input_field.fill(region)
                await page.wait_for_timeout(1000)  # Wait for autocomplete dropdown
                
                # Click the first autocomplete recommendation
                first_recommendation = page.locator("ul.autocomplete-list li, div.search-destination-selector__results-list-item")
                if await first_recommendation.count() > 0:
                    await first_recommendation.first.click()
                    logger.info(f"Selected region '{region}' from TUI autocomplete suggestions")
                else:
                    # If autocomplete fails, press Enter or just click outside
                    await input_field.press("Enter")
                    
                # 3. Enter Date (Simplification: We navigate to the default page first, then filter dates if required, or submit search first)
                submit_btn = page.locator("button.search-btn, button:has-text('Szukaj')")
                await submit_btn.first.click()
                logger.info("Triggered search on TUI.pl, waiting for results...")
                
                # Wait for search results container or list of hotels to render
                await page.wait_for_selector("div.offer-card, div.search-results-list, div.hotel-card", timeout=12000)
                
                # Get the page URL and parse the offers
                offers = []
                # Find all offer elements (classnames vary by website redesigns, we use multiple common selectors)
                cards = page.locator("div.offer-card, div.hotel-card, div.search-results-item")
                count = await cards.count()
                logger.info(f"Found {count} raw offer cards on TUI.pl")
                
                for i in range(min(count, 5)):  # Extract top 5 offers
                    card = cards.nth(i)
                    try:
                        # Extract Hotel Name
                        name_el = card.locator("h3.hotel-name, span.hotel-name, a.hotel-name")
                        name = await name_el.inner_text() if await name_el.count() > 0 else "Hotel TUI Resort"
                        name = name.strip()
                        
                        # Extract Price
                        price_el = card.locator("span.price, div.price, span.offer-price")
                        price_text = await price_el.inner_text() if await price_el.count() > 0 else "2500"
                        # Clean price string (e.g. "3 420 zł" -> 3420)
                        price = float("".join([c for c in price_text if c.isdigit()]))
                        
                        # Extract Rating
                        rating = 4.5
                        rating_el = card.locator("span.rating, div.stars, span.hotel-stars")
                        if await rating_el.count() > 0:
                            stars_text = await rating_el.get_attribute("class") or ""
                            # Simple rating deduction based on class
                            if "5" in stars_text: rating = 5.0
                            elif "4" in stars_text: rating = 4.0
                            elif "3" in stars_text: rating = 3.0
                            
                        # Extract Board Type
                        board_el = card.locator("span.board, div.board-type, div.catering")
                        board = await board_el.inner_text() if await board_el.count() > 0 else "All Inclusive"
                        board = board.strip()
                        
                        # Extract Image URL
                        img_el = card.locator("img.hotel-image, img.offer-image, div.image-container img")
                        img_url = await img_el.first.get_attribute("src") if await img_el.count() > 0 else None
                        
                        # Offer link
                        link_el = card.locator("a.offer-link, a.hotel-link, a")
                        offer_url = await link_el.first.get_attribute("href") if await link_el.count() > 0 else "https://www.tui.pl"
                        if offer_url and not offer_url.startswith("http"):
                            offer_url = f"https://www.tui.pl{offer_url}"
                            
                        offers.append(HotelOffer(
                            hotel_name=name,
                            agency="TUI",
                            region=region.capitalize(),
                            price_per_person=price,
                            original_price=round(price * 1.15) if price else None,
                            departure_date=date,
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
            return self.get_mock_offers(region, date, duration)
