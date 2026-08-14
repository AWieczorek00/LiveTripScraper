import asyncio
import logging
from typing import List
from app.models import HotelOffer
from app.scrapers.tui import TuiScraper
from app.scrapers.itaka import ItakaScraper
from app.scrapers.rainbow import RainbowScraper
from app.scrapers.coral import CoralTravelScraper
from app.services.google_lookup import GoogleLookupService

logger = logging.getLogger(__name__)

class ScraperFactory:
    def __init__(self):
        self.scrapers = [
            TuiScraper(),
            ItakaScraper(),
            RainbowScraper(),
            # CoralTravelScraper()  # Disabled temporarily due to bot protection
        ]
        self.google_lookup_service = GoogleLookupService(concurrency_limit=10)

    async def run_all(self, region: str, date_from: str, date_to: str, duration: int, adults: int = 2, board_type: str = None) -> List[HotelOffer]:
        logger.info(f"Triggering parallel scraping for all agencies (Region: {region}, DateFrom: {date_from}, DateTo: {date_to})")
        
        # Schedule all scrapers to run concurrently
        tasks = [
            scraper.scrape(region=region, date_from=date_from, date_to=date_to, duration=duration, adults=adults, board_type=board_type)
            for scraper in self.scrapers
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_offers = []
        for r, scraper in zip(results, self.scrapers):
            if isinstance(r, Exception):
                logger.error(f"Scraper {scraper.agency_name} raised an unhandled exception: {r}")
            elif isinstance(r, list):
                all_offers.extend(r)
                
        # Enrich all gathered offers with Google ratings & reviews in parallel
        try:
            logger.info("Enriching offers with Google rating details...")
            all_offers = await self.google_lookup_service.lookup_offers(all_offers)
        except Exception as e:
            logger.error(f"Failed to enrich offers with Google details: {e}")

        # Sort offers by price ascending
        all_offers.sort(key=lambda x: x.price_per_person)
        
        logger.info(f"Scraping completed. Aggregated {len(all_offers)} offers in total.")
        return all_offers
