import os

import requests
from typing import Dict, Optional

API_KEY = os.getenv("WEATHER_API_KEY", "f2fcafa45ae692a24b5d6d977dae3eb9")


def geocode_city(city: str) -> Optional[Dict[str, float]]:
    url = "http://api.openweathermap.org/geo/1.0/direct"
    params = {"q": city, "limit": 1, "appid": API_KEY}
    r = requests.get(url, params=params, timeout=10)
    if r.status_code != 200 or not r.json():
        return None
    d = r.json()[0]
    return {"lat": d["lat"], "lon": d["lon"]}