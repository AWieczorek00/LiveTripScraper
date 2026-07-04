import asyncio
import logging
from app.models import HotelOffer
from app.services.google_lookup import GoogleLookupService

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("test-google-lookup")

async def test_google_lookup():
    test_offers = [
        HotelOffer(
            hotel_name="Creta Maris Beach Resort",
            agency="TUI",
            region="Kreta",
            price_per_person=3200.0,
            original_price=3680.0,
            departure_date="2026-07-15",
            duration_days=7,
            board_type="All Inclusive",
            rating=5.0,
            image_url="https://images.unsplash.com/photo-1540555700478-4be289fbecef",
            offer_url="https://www.tui.pl/offer-1"
        ),
        HotelOffer(
            hotel_name="Mitsis Laguna Resort & Spa",
            agency="Itaka",
            region="Kreta",
            price_per_person=3800.0,
            original_price=4200.0,
            departure_date="2026-07-15",
            duration_days=7,
            board_type="All Inclusive",
            rating=4.8,
            image_url="https://images.unsplash.com/photo-1584132967334",
            offer_url="https://www.itaka.pl/offer-2"
        )
    ]
    
    logger.info("Initializing GoogleLookupService...")
    lookup_service = GoogleLookupService(concurrency_limit=2)
    
    logger.info("Running Google lookups...")
    enriched_offers = await lookup_service.lookup_offers(test_offers)
    
    logger.info("\n--- Results ---")
    for offer in enriched_offers:
        logger.info(f"Hotel: {offer.hotel_name}")
        logger.info(f"  Google Rating: {offer.google_rating}")
        logger.info(f"  Google Reviews: {offer.google_reviews_count}")
        logger.info(f"  Google URL: {offer.google_url}")
        logger.info("-" * 20)

if __name__ == "__main__":
    asyncio.run(test_google_lookup())
