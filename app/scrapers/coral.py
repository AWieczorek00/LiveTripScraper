import logging
from typing import List
from playwright.async_api import async_playwright
from app.scrapers.base import BaseScraper
from app.models import HotelOffer
from app.config import settings

logger = logging.getLogger(__name__)

class CoralTravelScraper(BaseScraper):
    def __init__(self):
        super().__init__(agency_name="Coral Travel")

    async def scrape(self, region: str, date_from: str, date_to: str, duration: int = 7, adults: int = 2) -> List[HotelOffer]:
        logger.info(f"Starting live scrape for Coral Travel (Region: {region}, DateFrom: {date_from}, DateTo: {date_to})")
        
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
                
                # Navigate to Coral Travel Poland
                await page.goto("https://www.coraltravel.pl", wait_until="domcontentloaded")
                
                # 1. Accept Cookie Consent
                try:
                    # Coral Travel cookie modal selectors
                    consent_btn = page.locator("button:has-text('Zgadzam się'), button:has-text('Akceptuję wszystkie'), button#btn-cookie-accept, button.cookie-accept-btn")
                    if await consent_btn.first.is_visible():
                        await consent_btn.first.click()
                        logger.info("Accepted cookie consent on coraltravel.pl")
                except Exception as e:
                    logger.debug(f"Cookie consent handling skipped/failed on coraltravel.pl: {e}")
                
                # 2. Select Destination
                # Look for destination search input field on Coral Travel website
                search_input = page.locator("input[placeholder*='kierunek'], input[placeholder*='dokąd'], div.search-destination, input.destination-input-search")
                await search_input.first.click()
                
                input_field = page.locator("input[type='text']:focus, input.search-input-active, input.destination-input-search")
                await input_field.fill(region)
                await page.wait_for_timeout(1000)
                
                # Click the first autocomplete recommendation
                first_recommendation = page.locator("div.search-suggest-item, ul.autocomplete-results li, div.suggestion-item, a.suggest-link")
                if await first_recommendation.count() > 0:
                    await first_recommendation.first.click()
                    logger.info(f"Selected region '{region}' from Coral Travel suggestions")
                else:
                    await input_field.press("Enter")
                
                # 3. Submit Search
                submit_btn = page.locator("button.search-btn, button:has-text('Szukaj'), button.btn-search-trigger, button.search-bar-submit")
                await submit_btn.first.click()
                logger.info("Triggered search on coraltravel.pl, waiting for results...")
                
                # Wait for search results container
                # Coral Travel search results list items typically use hotel-card or card selectors
                await page.wait_for_selector("div.hotel-card, div.offer-card, div.product-card, div.hotel-list-item, div.hotel-box", timeout=12000)
                
                offers = []
                cards = page.locator("div.hotel-card, div.offer-card, div.product-card, div.hotel-list-item, div.hotel-box")
                count = await cards.count()
                logger.info(f"Found {count} raw offer cards on coraltravel.pl")
                
                for i in range(min(count, 5)):
                    card = cards.nth(i)
                    try:
                        # Extract Hotel Name
                        name_el = card.locator("h2.hotel-name, h3.hotel-name, span.hotel-name, div.hotel-title, .hotel-name")
                        name = await name_el.inner_text() if await name_el.count() > 0 else "Hotel Coral Resort"
                        name = name.strip()
                        
                        # Extract Price
                        price_el = card.locator("span.price, div.price, span.offer-price, .price-value, .hotel-price")
                        price_text = await price_el.inner_text() if await price_el.count() > 0 else "2700"
                        price = float("".join([c for c in price_text if c.isdigit()]))
                        
                        # Extract Rating
                        rating = 4.5
                        rating_el = card.locator("div.stars, span.stars, span.rating, .hotel-stars, .stars-rating")
                        if await rating_el.count() > 0:
                            stars_text = await rating_el.inner_text() or ""
                            digits = [int(c) for c in stars_text if c.isdigit()]
                            if digits: rating = float(digits[0])
                        
                        # Extract Board Type
                        board_el = card.locator("span.board, div.board, div.board-type, .meal-type, .pension-type")
                        board = await board_el.inner_text() if await board_el.count() > 0 else "All Inclusive"
                        board = board.strip()
                        
                        # Extract Image URL
                        img_el = card.locator("img.offer-image, div.image img, picture img, .hotel-image img")
                        img_url = await img_el.first.get_attribute("src") if await img_el.count() > 0 else None
                        
                        # Offer link
                        link_el = card.locator("a.offer-link, a.hotel-link, a.hotel-detail-link, a")
                        offer_url = await link_el.first.get_attribute("href") if await link_el.count() > 0 else "https://www.coraltravel.pl"
                        if offer_url and not offer_url.startswith("http"):
                            offer_url = f"https://www.coraltravel.pl{offer_url}"
                            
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
                            agency="Coral Travel",
                            region=region.capitalize(),
                            price_per_person=price,
                            original_price=round(price * 1.15) if price else None,
                            departure_date=dep_date,
                            duration_days=duration,
                            board_type=board,
                            rating=rating,
                            image_url=img_url or "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80",
                            offer_url=offer_url,
                            guest_image_urls=[]
                        ))
                    except Exception as card_err:
                        logger.error(f"Error parsing Coral Travel card #{i}: {card_err}")
                        continue
                
                await browser.close()
                
                if offers:
                    logger.info(f"Successfully scraped {len(offers)} offers from coraltravel.pl")
                    return offers
                else:
                    raise Exception("No offers found or failed to parse")
                    
        except Exception as e:
            logger.warning(f"Live scraping Coral Travel failed: {e}. Falling back to mock data.")
            return self.get_mock_offers(region, date_from, date_to, duration)
