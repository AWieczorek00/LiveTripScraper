import logging
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models import ScrapeRequest, ScrapeResponse
from app.scrapers.factory import ScraperFactory
import os
from app.config import settings

# Force headed mode for local run to bypass bot protection
if os.environ.get("RUNNING_IN_DOCKER") != "true":
    os.environ["SCRAPER_PLAYWRIGHT_HEADLESS"] = "False"

import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("scraper-service")

app = FastAPI(
    title="Travel Portal Scraper Service",
    description="FastAPI microservice that scrapes hotel offers from TUI, Itaka, and Rainbow.",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scraper_factory = ScraperFactory()

@app.get("/")
async def health_check():
    return {"status": "healthy", "service": "travel-scraper-service"}

@app.post("/api/scrape", response_model=ScrapeResponse)
async def scrape_hotels(request: ScrapeRequest):
    search_destination = request.region or request.country
    if not search_destination:
        raise HTTPException(status_code=400, detail="Either 'region' or 'country' must be provided.")
        
    from datetime import datetime
    try:
        d_from = datetime.strptime(request.date_from, "%Y-%m-%d")
        d_to = datetime.strptime(request.date_to, "%Y-%m-%d")
        max_dur = (d_to - d_from).days + 1
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
        
    actual_duration = request.duration
    if actual_duration and actual_duration > max_dur > 0:
        actual_duration = max_dur
        
    logger.info(f"Received scrape request: Destination={search_destination}, DateFrom={request.date_from}, DateTo={request.date_to}, Duration={actual_duration}")
    
    try:
        offers = await scraper_factory.run_all(
            region=search_destination,
            date_from=request.date_from,
            date_to=request.date_to,
            duration=actual_duration,
            adults=request.adults,
            board_type=request.board_type
        )
        # Apply filters
        filtered_offers = []
        for offer in offers:
            if not request.region and request.country:
                offer.country = request.country.capitalize()
                offer.region = None
            else:
                if request.region:
                    offer.region = request.region.capitalize()
                if request.country:
                    offer.country = request.country.capitalize()
                    

            if request.max_price is not None and offer.price_per_person > request.max_price:
                logger.info(f"Dropped {offer.hotel_name} ({offer.agency}) due to price {offer.price_per_person}")
                continue
            if request.board_type is not None and request.board_type.lower() not in offer.board_type.lower():
                logger.info(f"Dropped {offer.hotel_name} ({offer.agency}) due to board {offer.board_type}")
                continue
            if request.min_google_rating is not None:
                if offer.google_rating is None or offer.google_rating < request.min_google_rating:
                    logger.info(f"Dropped {offer.hotel_name} ({offer.agency}) due to google rating {offer.google_rating}")
                    continue
            if request.min_rating is not None and offer.rating < request.min_rating:
                logger.info(f"Dropped {offer.hotel_name} ({offer.agency}) due to rating {offer.rating}")
                continue
            if request.country is not None and offer.country is not None and request.country.lower() != offer.country.lower():
                logger.info(f"Dropped {offer.hotel_name} ({offer.agency}) due to country {offer.country}")
                continue
                
            # Filter by duration (+/- 1 day)
            if actual_duration:
                if offer.duration_days is not None and not (actual_duration - 1 <= offer.duration_days <= actual_duration + 1):
                    logger.info(f"Dropped {offer.hotel_name} ({offer.agency}) due to duration {offer.duration_days}")
                    continue
                    
            filtered_offers.append(offer)
            
        return ScrapeResponse(
            success=True,
            message=f"Successfully retrieved and filtered offers for {search_destination} from {request.date_from} to {request.date_to}",
            offers_count=len(filtered_offers),
            offers=filtered_offers
        )
    except Exception as e:
        logger.error(f"Error during scraping process: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during the scraping process: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
