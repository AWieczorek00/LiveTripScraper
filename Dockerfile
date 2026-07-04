FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# Ustawienie katalogu roboczego w kontenerze
WORKDIR /app

# Skopiowanie pliku z wymaganiami
COPY requirements.txt .

# Instalacja zależności Pythona
RUN pip install --no-cache-dir -r requirements.txt

# Skopiowanie kodu aplikacji
COPY app ./app

# Oznaczenie środowiska jako Docker (w celu automatycznego przełączenia Edge na Chromium)
ENV RUNNING_IN_DOCKER=true

# Port FastAPI
EXPOSE 8000

# Polecenie startowe
CMD ["python", "-m", "app.main"]
