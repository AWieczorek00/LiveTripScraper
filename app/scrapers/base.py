import abc
import random
import logging
from typing import List
from app.models import HotelOffer
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class BaseScraper(abc.ABC):
    def __init__(self, agency_name: str):
        self.agency_name = agency_name

    @abc.abstractmethod
    async def scrape(self, region: str, date: str, duration: int = 7, adults: int = 2) -> List[HotelOffer]:
        """
        Scrape hotel offers from the agency.
        """
        pass

    def get_mock_offers(self, region: str, date: str, duration: int = 7) -> List[HotelOffer]:
        """
        Generates realistic mock hotel offers when scraping is blocked or fails.
        """
        logger.info(f"Generating mock data for {self.agency_name} (Region: {region}, Date: {date})")
        
        # Region-specific hotel details to make the mock data look authentic
        region_db = {
            "kreta": [
                {"name": "Creta Maris Beach Resort", "rating": 5.0, "board": "All Inclusive", "base_price": 3200, "img": "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=600&q=80"},
                {"name": "Mitsis Laguna Resort & Spa", "rating": 5.0, "board": "All Inclusive", "base_price": 3800, "img": "https://images.unsplash.com/photo-1584132967334-10e028bd69f7?auto=format&fit=crop&w=600&q=80"},
                {"name": "Grecotel Amirandes Boutique Resort", "rating": 5.0, "board": "Breakfast & Dinner", "base_price": 4200, "img": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=600&q=80"},
                {"name": "Eri Beach & Village", "rating": 4.0, "board": "All Inclusive", "base_price": 2400, "img": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"},
                {"name": "Mari Kristin Beach Hotel", "rating": 4.0, "board": "Breakfast", "base_price": 1900, "img": "https://images.unsplash.com/photo-1455587734955-081b22074882?auto=format&fit=crop&w=600&q=80"}
            ],
            "teneryfa": [
                {"name": "Hard Rock Hotel Tenerife", "rating": 5.0, "board": "Breakfast & Dinner", "base_price": 4500, "img": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"},
                {"name": "GF Victoria", "rating": 5.0, "board": "All Inclusive", "base_price": 4900, "img": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80"},
                {"name": "Bahia Principe Sunlight Tenerife", "rating": 4.5, "board": "All Inclusive", "base_price": 3100, "img": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=600&q=80"},
                {"name": "Sol Tenerife", "rating": 4.0, "board": "Breakfast", "base_price": 2300, "img": "https://images.unsplash.com/photo-1540541338287-41700207dee6?auto=format&fit=crop&w=600&q=80"}
            ],
            "hurghada": [
                {"name": "Albatros Palace Resort", "rating": 5.0, "board": "All Inclusive", "base_price": 2600, "img": "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=600&q=80"},
                {"name": "Steigenberger ALDAU Beach Hotel", "rating": 5.0, "board": "All Inclusive", "base_price": 3400, "img": "https://images.unsplash.com/photo-1529290130-4ca3753253ae?auto=format&fit=crop&w=600&q=80"},
                {"name": "Jungle Aqua Park Resort", "rating": 4.5, "board": "All Inclusive", "base_price": 2200, "img": "https://images.unsplash.com/photo-1439066615861-d1af74d74000?auto=format&fit=crop&w=600&q=80"},
                {"name": "Desert Rose Resort", "rating": 4.5, "board": "All Inclusive", "base_price": 2000, "img": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&q=80"}
            ],
            "riwiera turecka": [
                {"name": "Delphin Imperial Luxury Resort", "rating": 5.0, "board": "All Inclusive", "base_price": 3500, "img": "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=600&q=80"},
                {"name": "Rixos Premium Belek", "rating": 5.0, "board": "All Inclusive", "base_price": 4800, "img": "https://images.unsplash.com/photo-1512917774080-9991f1c4c750?auto=format&fit=crop&w=600&q=80"},
                {"name": "Titanic Mardan Palace", "rating": 5.0, "board": "All Inclusive", "base_price": 5200, "img": "https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=600&q=80"},
                {"name": "Limak Lara Deluxe Hotel", "rating": 4.5, "board": "All Inclusive", "base_price": 2900, "img": "https://images.unsplash.com/photo-1564507592333-c60657eea523?auto=format&fit=crop&w=600&q=80"}
            ]
        }
        
        normalized_region = region.strip().lower()
        hotels = region_db.get(normalized_region)
        
        # Default generator if the region isn't pre-configured
        if not hotels:
            hotels = [
                {"name": f"{region} Grand Resort & Spa", "rating": 5.0, "board": "All Inclusive", "base_price": 3000, "img": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"},
                {"name": f"{region} Garden Beach Hotel", "rating": 4.0, "board": "All Inclusive", "base_price": 2200, "img": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"},
                {"name": f"Hotel {region} Royal Palms", "rating": 4.5, "board": "Breakfast & Dinner", "base_price": 2600, "img": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=600&q=80"}
            ]
            
        results = []
        for h in hotels:
            # Add a slight randomized pricing offset depending on the agency
            agency_offset = {
                "TUI": 0,
                "Itaka": -150 + random.randint(-50, 50),
                "Rainbow": 100 + random.randint(-40, 40)
            }.get(self.agency_name, 0)
            
            # Pricing adjustments depending on duration
            duration_factor = duration / 7.0
            price = round((h["base_price"] + agency_offset) * duration_factor)
            original_price = round(price * random.choice([1.1, 1.15, 1.2])) if random.random() > 0.4 else None
            
            results.append(HotelOffer(
                hotel_name=h["name"],
                agency=self.agency_name,
                region=region.capitalize(),
                price_per_person=price,
                original_price=original_price,
                departure_date=date,
                duration_days=duration,
                board_type=h["board"],
                rating=h["rating"],
                image_url=h["img"],
                offer_url=f"https://www.{self.agency_name.lower()}.pl/szukaj-oferty?region={region}&date={date}"
            ))
            
        return results
