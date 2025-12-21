import requests
from datetime import date, timedelta
from typing import List, Dict, Optional, Tuple
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

import os

CLIENT_ID = os.getenv("XWEATHER_CLIENT_ID", "3tfxDnam5YLirkpPEzSML")
CLIENT_SECRET = os.getenv("XWEATHER_CLIENT_SECRET", "NlMpeUTAXmHPNyqzKLAUC6fZvXGGjMZntGIlOVGm")

BASE_URL = "https://data.api.xweather.com/conditions/summary/"

session = requests.Session()
retries = Retry(
    total=5,
    backoff_factor=1,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=["GET"],
)
adapter = HTTPAdapter(max_retries=retries)
session.mount("https://", adapter)


def fetch_summary_coords(lat: float, lon: float, day: date) -> Optional[Dict]:
    params = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "p": f"{lat},{lon}",
        "from": day.isoformat(),
        "to": day.isoformat(),
    }

    try:
        r = session.get(BASE_URL, params=params, timeout=10)
    except requests.exceptions.RequestException:
        return None

    if r.status_code != 200:
        return None

    data = r.json()
    response_list = data.get("response")
    if not response_list:
        return None

    periods = response_list[0].get("periods", [])
    if not periods:
        return None

    p = periods[0]

    iso = p.get("dateTimeISO")
    if not iso:
        return None

    temp_block = p.get("temp", {})
    temp = temp_block.get("avgC")

    wind_block = p.get("windSpeed", {})
    wind = wind_block.get("avgMPS")

    precip_block = p.get("precip", {})
    precip = precip_block.get("totalMM") or 0.0

    weather_block = p.get("weather", {})
    desc = (
        weather_block.get("phrase")
        or weather_block.get("primary")
        or "Нет данных"
    )

    return {
        "date": day.isoformat(),
        "temperature": float(temp) if temp is not None else None,
        "wind": float(wind) if wind is not None else None,
        "precipitation_mm": float(precip),
        "description": desc,
    }


def fetch_climate_estimate_coords(
    lat: float, lon: float, target_day: date
) -> Dict:

    temps = []
    winds = []
    precips = []
    desc_list = []

    for year_shift in range(1, 21):
        hist_day = target_day.replace(year=target_day.year - year_shift)

        summary = fetch_summary_coords(lat, lon, hist_day)
        if not summary:
            continue

        if summary["temperature"] is not None:
            temps.append(summary["temperature"])
        if summary["wind"] is not None:
            winds.append(summary["wind"])

        if summary["precipitation_mm"] is not None:
            precips.append(summary["precipitation_mm"])

        desc_list.append(summary["description"])

    def avg(lst):
        return sum(lst) / len(lst) if lst else None

    return {
        "date": target_day.isoformat(),
        "temperature": avg(temps),
        "wind": avg(winds),
        "precipitation_mm": avg(precips),
        "description": desc_list[0] if desc_list else "Нет данных (климат)",
    }


def get_weather_for_trip_coords(
    lat: float,
    lon: float,
    start: date,
    duration_days: int,
) -> List[Dict]:

    today = date.today()
    results = []

    for i in range(duration_days):
        day = start + timedelta(days=i)
        offset = (day - today).days

        if offset <= 15:
            summary = fetch_summary_coords(lat, lon, day)
            if summary:
                results.append(summary)
                continue

            clim = fetch_climate_estimate_coords(lat, lon, day)
        results.append(clim)

    return results
