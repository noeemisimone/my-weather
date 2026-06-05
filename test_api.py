import os
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")
WEATHER_ENDPOINT = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_ENDPOINT = "https://api.openweathermap.org/data/2.5/forecast"


def get_weather(city):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "en",
    }
    try:
        response = requests.get(WEATHER_ENDPOINT, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 404:
            return None
        print(f"HTTP error fetching weather for {city}: {exc}")
        return None
    except requests.exceptions.ConnectionError:
        return None


def get_forecast(city):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "en",
        "cnt": 4,
    }
    response = requests.get(FORECAST_ENDPOINT, params=params)
    response.raise_for_status()
    data = response.json()

    return [
        {
            "time": datetime.fromtimestamp(entry["dt"]).strftime("%H:%M"),
            "temp": entry["main"]["temp"],
            "description": entry["weather"][0]["description"],
        }
        for entry in data["list"]
    ]


def get_forecast_5days(city):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "it",
    }
    try:
        response = requests.get(FORECAST_ENDPOINT, params=params, timeout=5)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.HTTPError:
        return None
    except requests.exceptions.ConnectionError:
        return None

    data = response.json()
    forecasts = []
    for entry in data["list"]:
        if "12:00:00" not in entry["dt_txt"]:
            continue
        date_obj = datetime.strptime(entry["dt_txt"], "%Y-%m-%d %H:%M:%S")
        forecasts.append({
            "date": date_obj.strftime("%A %d/%m"),
            "temp": int(entry["main"]["temp"]),
            "temp_min": int(entry["main"]["temp_min"]),
            "temp_max": int(entry["main"]["temp_max"]),
            "description": entry["weather"][0]["description"],
            "humidity": entry["main"]["humidity"],
        })
        if len(forecasts) == 5:
            break
    return forecasts


def get_weather_emoji(description):
    desc = description.lower()
    if "sereno" in desc or "sole" in desc:
        return "☀️"
    if "nuvoloso" in desc or "nuvol" in desc:
        return "☁️"
    if "pioggia" in desc or "piogg" in desc:
        return "🌧️"
    if "temporale" in desc:
        return "⛈️"
    if "neve" in desc:
        return "❄️"
    if "nebbia" in desc or "foschia" in desc:
        return "🌫️"
    return "🌡️"


def format_weather(data):
    description = data["weather"][0]["description"]
    return {
        "city": data["name"],
        "country": data.get("sys", {}).get("country"),
        "lat": data.get("coord", {}).get("lat"),
        "lon": data.get("coord", {}).get("lon"),
        "temperature": data["main"]["temp"],
        "description": description,
        "humidity": data["main"]["humidity"],
        "emoji": get_weather_emoji(description),
    }


if __name__ == "__main__":
    data = get_weather("Rome")
    weather = format_weather(data)
    print(weather)
    print(get_forecast("Rome"))
