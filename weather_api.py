import os
import requests
from urllib.parse import quote
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")
if not API_KEY:
    raise ValueError("Set OPENWEATHER_API_KEY in .env")

app = FastAPI()

@app.get("/weather")
def get_weather(city: str):
    # Fix 5: Input validation
    if not city or not city.strip():
        raise HTTPException(status_code=400, detail="City name cannot be empty.")

    # Fix 1: URL encode city | Fix 2: HTTPS
    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={quote(city)}&appid={API_KEY}&units=metric"
    )

    # Fix 3 & 4: Timeout + network error handling
    try:
        resp = requests.get(url, timeout=10)
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Network error: {e}")

    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)

    # Fix 6: KeyError handling
    try:
        data = resp.json()
        weather = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        feels = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
    except (KeyError, IndexError) as e:
        raise HTTPException(status_code=500, detail=f"Unexpected API response format: {e}")

    return {
        "city": city,
        "condition": weather,
        "temperature": temp,
        "feels_like": feels,
        "humidity": humidity
    }