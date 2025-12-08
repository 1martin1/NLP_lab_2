import requests
import os
from datetime import datetime, timedelta


def get_weather_forecast(city: str, days: int) -> list[dict] | None:
    api_key = os.getenv("WEATHER_API_KEY")

    if not api_key:
        raise RuntimeError("Не найден ключ WEATHER_API_KEY")

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
        "lang": "ru"
    }

    response = requests.get(url, params=params, timeout=10)

    if response.status_code != 200:
        return None

    data = response.json()
    forecasts = data["list"]

    result = []

    today = datetime.now().date()

    for day_offset in range(days):
        target_date = today + timedelta(days=day_offset)

        day_data = [
            x for x in forecasts
            if datetime.fromtimestamp(x["dt"]).date() == target_date
        ]

        if not day_data:
            continue

        avg_temp = sum(x["main"]["temp"] for x in day_data) / len(day_data)
        max_wind = max(x["wind"]["speed"] for x in day_data)

        precipitation = 0.0
        for x in day_data:
            if "rain" in x and "3h" in x["rain"]:
                precipitation += x["rain"]["3h"]

        description = day_data[0]["weather"][0]["description"]

        result.append({
            "date": target_date.isoformat(),
            "temperature": round(avg_temp, 1),
            "wind": round(max_wind, 1),
            "precipitation_mm": round(precipitation, 1),
            "description": description
        })

    return result
