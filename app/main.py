import logging
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models import ScrapeRequest, ScrapeResponse
from app.scrapers.factory import ScraperFactory
from app.config import settings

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
    logger.info(f"Received scrape request: Region={request.region}, DateFrom={request.date_from}, DateTo={request.date_to}, Duration={request.duration}")
    
    try:
        offers = await scraper_factory.run_all(
            region=request.region,
            date_from=request.date_from,
            date_to=request.date_to,
            duration=request.duration,
            adults=request.adults
        )
        
        return ScrapeResponse(
            success=True,
            message=f"Successfully retrieved offers for {request.region} from {request.date_from} to {request.date_to}",
            offers_count=len(offers),
            offers=offers
        )
    except Exception as e:
        logger.error(f"Error during scraping process: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during the scraping process: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
