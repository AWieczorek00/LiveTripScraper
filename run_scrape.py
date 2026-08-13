import asyncio
import json
import os
import sys

# Force headed mode for local run to bypass bot protection
os.environ["SCRAPER_PLAYWRIGHT_HEADLESS"] = "False"

# Ensure the root of the project is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.scrapers.factory import ScraperFactory
from app.models import HotelOffer

async def main():
    region = "Grecja"
    date_from = "2026-10-01"
    date_to = "2026-10-20"
    max_price = 2500.0
    
    print(f"Starting scraping for region: {region}, from: {date_from} to: {date_to}...")
    
    factory = ScraperFactory()
    offers = await factory.run_all(
        region=region,
        date_from=date_from,
        date_to=date_to,
        duration=7,
        adults=2
    )
    
    # Filter offers by price, board type (All Inclusive), and Google rating (>= 4.0)
    filtered_offers = [
        offer for offer in offers 
        if offer.price_per_person <= max_price 
        and "all inclusive" in offer.board_type.lower()
        and offer.google_rating is not None
        and offer.google_rating >= 4.0
    ]
    
    print(f"Total offers retrieved: {len(offers)}")
    print(f"Offers matching criteria (Price <= {max_price}, All Inclusive, Google Rating >= 4.0): {len(filtered_offers)}")
    
    # Serialize results to json
    results_data = [offer.model_dump() for offer in filtered_offers]
    
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results_data, f, indent=4, ensure_ascii=False)
        
    print(f"Saved results to: {output_path}")
    
    for i, offer in enumerate(filtered_offers, 1):
        print(f"\n[{i}] {offer.hotel_name} ({offer.agency})")
        print(f"    Region: {offer.region}")
        print(f"    Cena: {offer.price_per_person} PLN (Oryginalna: {offer.original_price} PLN)")
        print(f"    Termin: {offer.departure_date} (Dni: {offer.duration_days})")
        print(f"    Ocena: {offer.rating} / Google: {offer.google_rating} ({offer.google_reviews_count} opinii)")
        print(f"    Wyżywienie: {offer.board_type}")
        print(f"    Oferta: {offer.offer_url}")

if __name__ == "__main__":
    asyncio.run(main())
