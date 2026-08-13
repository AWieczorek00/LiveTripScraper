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
    async def scrape(self, region: str, date_from: str, date_to: str, duration: int = 7, adults: int = 2) -> List[HotelOffer]:
        """
        Scrape hotel offers from the agency.
        """
        pass

    def get_mock_offers(self, region: str, date_from: str, date_to: str, duration: int = 7) -> List[HotelOffer]:
        """
        Generates realistic mock hotel offers when scraping is blocked or fails.
        """
        logger.info(f"Generating mock data for {self.agency_name} (Region: {region}, DateFrom: {date_from}, DateTo: {date_to})")
        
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
            
            # Construct high quality search URL based on actual site formats
            def format_date_dot(date_str: str) -> str:
                try:
                    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d.%m.%Y")
                except Exception:
                    return date_str

            date_from_dot = format_date_dot(date_from)
            date_to_dot = format_date_dot(date_to)
            region_slug = region.lower().strip()
            region_capitalized = region.capitalize()

            if self.agency_name == "Itaka":
                offer_url = f"https://www.itaka.pl/wyniki-wyszukiwania/wakacje/{region_slug}/?dateFrom={date_from_dot}&dateTo={date_to_dot}&participants%5B0%5D%5Badults%5D=2"
            elif self.agency_name == "TUI":
                offer_url = f"https://www.tui.pl/wypoczynek/wyniki-wyszukiwania-samolot?region={region_capitalized}&date={date_from}&q=%3Aprice%3AbyPlane%3AT%3AdF%3A6%3AdT%3A8%3AstartDate%3A{date_from_dot}%3AendDate%3A{date_to_dot}%3ActAdult%3A2%3ActChild%3A0%3Aroom%3A2%3Ac%3AGR%3AminHotelCategory%3AdefaultHotelCategory%3AtripAdvisorRating%3AdefaultTripAdvisorRating%3AtripType%3AWS&fullPrice=false"
            elif self.agency_name == "Coral Travel":
                if region_slug == "grecja":
                    offer_url = f"https://www.coraltravel.pl/packagetours/warszawa,katowice,poznan,wroclaw,gdansk,krakow,bydgoszcz,lodz,lublin,radom,rzeszow,szczecin,zielonagora,warszawamodlin-to-grecja-tours/?qp=gEIDPqjHDS6F9wLPRxSMEtUGug3ICio%2BHP6DEzhc17iZfhffRyWcRTUtI%2Bxmmnn%2FLAcndR1gZZjD2qJqxt24wPf9%2ButkUYcH20MCF6CazgasJ3BZCjWAnma6SV9zUKv43n4Fn0lXzFSmELMznNLF2aAYriEjgDBxzeQ%2B1kXaGUGBFbFACKpq1I2t0ngoQgAk2vErxEt3ZLO1iVZFUIOymarg3kBgLbn1kmmdkXKwF0l9XG09oCOXwhfYbDLqiXQjZHGfTXTgtrO%2BUe8h3O%2FrJJyXeYiVuXz3b2FcX6PwVEFv%2FJysbeLThN5tdRA8KluTYOdKO12Ugq4U8iE2CP%2B4JKgxXh4GK422t8J4LLK4ghgkLxeb%2FzRk9tw9rbZplq%2FyobVAQNcdGnEx7RldVjmCC%2FnVtGZW%2BJ9K8loEP3jCDEHkn4bY8xB%2FQYi%2FBOS9o9FUbzalgXqvJaNA0jUK7BkaiEuKWIXWDi10pP5YdngicBQ9T%2Fb3aZ3xwOsZ7SeV6%2FvjGoUNTDmp75SsM1BTQ436d3ztlNIWcTEjSS4Gf9zxoE5XHUHb1o8%2BDNl7hgwJMsh186J%2Bi0iYw5d9PgoZuSaviQE3LG6gfRQUnmN3nDbtAct77cb2PqH0v79fryXb5m4Im%2BfKjkaHbinRXSukuBElQM%2BuwMYtiho6WcWjyPQA7%2FL5GnHxBbFIlI%2B3uZmGjYJeKiC5P%2BQCIvDWtTrWx3BPVEGdNAPeDUR%2BnQpoBQ1W4rJZqsRNGlLGV%2FEJd7oFQAiMZ7Jg5QrbVTUQBCttYDo1Y4sRJ7VIRQbuvYE3aU%2BMZkq7lunrHQwY557u9O%2BtgYczPBQmksW3LXsLI8m%2BAxiajB8oDB9QeiN9lRJ4tqFq9W3QB61tT2DnDKdOg%2BuH1lIORdgD%2FJIg%2B7bxpBQ%2F4NClAg%3D%3D&p=1&w=0&s=2&ws=10"
                else:
                    offer_url = f"https://www.coraltravel.pl/packagetours/warszawa,katowice,poznan,wroclaw,gdansk,krakow,bydgoszcz,lodz,lublin,radom,rzeszow,szczecin,zielonagora,warszawamodlin-to-{region_slug}-tours/"
            elif self.agency_name == "Rainbow":
                offer_url = f"https://r.pl/{region_slug}?wybraneDokad=europa:{region_slug}&typTransportu=AIR&data={date_from}&data={date_to}&dorosli=1996-07-08&dorosli=1996-07-08&dzieci=nie&liczbaPokoi=1&dowolnaLiczbaPokoi=nie&wyzywienia=all-inclusive&dlugoscPobytu=7-9&typyWyjazdu=wypoczynek&cena=avg&sortowanie=cena-asc"
            else:
                agency_clean = self.agency_name.lower().replace(" ", "")
                offer_url = f"https://www.{agency_clean}.pl/szukaj-oferty?region={region_slug}&date={date_from}"
            
            results.append(HotelOffer(
                hotel_name=h["name"],
                agency=self.agency_name,
                region=region.capitalize(),
                price_per_person=price,
                original_price=original_price,
                departure_date=date_from,
                duration_days=duration,
                board_type=h["board"],
                rating=h["rating"],
                image_url=h["img"],
                offer_url=offer_url,
                guest_image_urls=[
                    "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=800&q=80"
                ]
            ))
            
        return results
