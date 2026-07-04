# Mikroserwis Scrapera Hoteli w Pythonie

Mikroserwis oparty na FastAPI, który wykorzystuje bibliotekę Playwright z przeglądarką Microsoft Edge do wyszukiwania i scrapowania pakietów wakacyjnych oraz ofert hoteli z polskich biur podróży: **TUI.pl**, **Itaka.pl** oraz **Rainbow (r.pl)**.

## Wymagania wstępne

- Python 3.10 lub nowszy
- Zainstalowana przeglądarka Microsoft Edge (standard w systemie Windows)

## Instalacja

1. Stwórz wirtualne środowisko (opcjonalne, ale zalecane):
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```

3. Zainstaluj sterowniki przeglądarek dla Playwright:
   ```bash
   playwright install chromium
   ```
   *Uwaga: Scrapery są skonfigurowane tak, aby uruchamiać lokalną przeglądarkę Microsoft Edge za pomocą parametru `channel: "msedge"`. Playwright bezpośrednio połączy się z przeglądarką zainstalowaną w Twoim systemie.*

## Konfiguracja

Możesz skonfigurować usługę za pomocą zmiennych środowiskowych:
- `SCRAPER_HOST` (domyślnie: `0.0.0.0`)
- `SCRAPER_PORT` (domyślnie: `8000`)
- `SCRAPER_PLAYWRIGHT_HEADLESS` (domyślnie: `True` – uruchamia Edge w tle)
- `SCRAPER_PLAYWRIGHT_CHANNEL` (domyślnie: `msedge`)
- `SCRAPER_FALLBACK_TO_MOCK` (domyślnie: `True` – w przypadku zablokowania przez tarcze anty-botowe generuje realistyczne oferty mockowe, co pozwala utrzymać działanie całego przepływu)

## Uruchamianie usługi

### Opcja 1: Uruchomienie lokalne (Python)
Uruchom aplikację FastAPI:
```bash
python -m app.main
```
Lub przy użyciu uvicorna:
```bash
uvicorn app.main:app --reload --port 8000
```

### Opcja 2: Uruchomienie za pomocą Docker Compose (Zalecane)
Upewnij się, że masz zainstalowany Docker oraz Docker Compose, a następnie uruchom:
```bash
docker-compose up --build
```
Kontener automatycznie pobierze zoptymalizowany obraz z gotowym środowiskiem Playwright, skonfiguruje zależności i uruchomi serwer na porcie `8000`. Kontener jest skonfigurowany tak, aby automatycznie korzystał ze zintegrowanej przeglądarki Chromium.

API będzie dostępne pod adresem `http://localhost:8000`. Możesz sprawdzić interaktywną dokumentację Swagger pod adresem `http://localhost:8000/docs`.


## Punkty końcowe API (Endpoints)

### 1. Sprawdzenie stanu (Health Check)
- **URL:** `/`
- **Metoda:** `GET`

### 2. Pobieranie ofert (Scrape Offers)
- **URL:** `/api/scrape`
- **Metoda:** `POST`
- **Treść żądania (Body):**
  ```json
  {
    "region": "Kreta",
    "date": "2026-07-15",
    "duration": 7,
    "adults": 2
  }
  ```
- **Przykładowa odpowiedź:**
  ```json
  {
    "success": true,
    "message": "Successfully retrieved offers for Kreta on 2026-07-15",
    "offers_count": 12,
    "offers": [
      {
        "hotel_name": "Creta Maris Beach Resort",
        "agency": "TUI",
        "region": "Kreta",
        "price_per_person": 3200.0,
        "original_price": 3680.0,
        "departure_date": "2026-07-15",
        "duration_days": 7,
        "board_type": "All Inclusive",
        "rating": 5.0,
        "image_url": "https://images.unsplash.com/...",
        "offer_url": "https://www.tui.pl/..."
      }
    ]
  }
  ```
