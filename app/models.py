from pydantic import BaseModel, Field
from typing import List, Optional

class ScrapeRequest(BaseModel):
    region: str = Field(..., description="Target travel region (e.g., Kreta, Teneryfa, Hurghada)")
    date_from: str = Field(..., description="Earliest departure date in YYYY-MM-DD format")
    date_to: str = Field(..., description="Latest departure date in YYYY-MM-DD format")
    duration: Optional[int] = Field(7, description="Duration in days, defaults to 7")
    adults: Optional[int] = Field(2, description="Number of adults, defaults to 2")

class HotelOffer(BaseModel):
    hotel_name: str = Field(..., description="Name of the hotel")
    agency: str = Field(..., description="Travel agency name (TUI, Itaka, Rainbow)")
    region: str = Field(..., description="Region of the hotel")
    price_per_person: float = Field(..., description="Price per person in PLN")
    original_price: Optional[float] = Field(None, description="Original price per person before discount, if available")
    departure_date: str = Field(..., description="Departure date (YYYY-MM-DD)")
    duration_days: int = Field(..., description="Duration of the trip in days")
    board_type: str = Field(..., description="Type of board (e.g., All Inclusive, Breakfast & Dinner)")
    rating: float = Field(..., description="Hotel star rating or customer rating (e.g., 4.0, 5.0)")
    image_url: Optional[str] = Field(None, description="URL to the hotel image")
    offer_url: Optional[str] = Field(None, description="URL to the detailed offer webpage")
    google_rating: Optional[float] = Field(None, description="Google star rating (e.g., 4.5)")
    google_reviews_count: Optional[int] = Field(None, description="Number of Google reviews")
    google_url: Optional[str] = Field(None, description="URL to the Google search/maps details")
    guest_image_urls: List[str] = Field(default=[], description="List of guest photo URLs from Google Maps")

class ScrapeResponse(BaseModel):
    success: bool
    message: str
    offers_count: int
    offers: List[HotelOffer]
