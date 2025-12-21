from datetime import datetime, timedelta

from src.schemas.state import AgentState
from src.schemas.schemas import (
    TripDates,
    WeatherResponse,
    WeatherDay
)

from src.tools.weather_api_tool import geocode_city
from src.tools.xweather_summary import get_weather_for_trip_coords


def resolve_trip_dates(parsed_trip: TripDates) -> TripDates:
    today = datetime.now().date()

    start = parsed_trip.start_date
    end = parsed_trip.end_date
    days = parsed_trip.days

    if start and end and not days:
        parsed_trip.days = (end - start).days + 1

    if start and parsed_trip.days and not end:
        parsed_trip.end_date = start + timedelta(days=parsed_trip.days - 1)

    if end and parsed_trip.days and not start:
        parsed_trip.start_date = end - timedelta(days=parsed_trip.days - 1)

    if not start and parsed_trip.days:
        parsed_trip.start_date = today
        parsed_trip.end_date = today + timedelta(days=parsed_trip.days - 1)

    if start and not parsed_trip.days and not end:
        parsed_trip.days = 1
        parsed_trip.end_date = start

    if not parsed_trip.start_date:
        parsed_trip.start_date = today
        if not parsed_trip.days:
            parsed_trip.days = 1
        parsed_trip.end_date = parsed_trip.start_date + timedelta(days=parsed_trip.days - 1)

    return parsed_trip


def weather_agent(state: AgentState) -> AgentState:
    location = state.get("location")
    trip_dates = state.get("trip_dates")

    missing = []
    if not location:
        missing.append("место похода")
    if not trip_dates or not trip_dates.start_date:
        missing.append("даты похода")

    if missing:
        state["final_answer"] = (
                "Чтобы рассказать о погоде, уточни, пожалуйста: "
                + ", ".join(missing)
        )
        state["history"].append(f"Weather agent asked clarification: {missing}")
        return state

    trip_dates = resolve_trip_dates(trip_dates)
    start_date = trip_dates.start_date
    days = trip_dates.days


    coords = geocode_city(location)

    if not coords:
        state["final_answer"] = f"Не удалось определить координаты для '{location}'."
        state["history"].append("Weather agent failed to geocode location.")
        return state

    lat, lon = coords["lat"], coords["lon"]


    raw_days = get_weather_for_trip_coords(lat, lon, start_date, days)

    weather_days = [
        WeatherDay(
            date=entry["date"],
            temperature=entry["temperature"],
            wind=entry["wind"],
            precipitation_mm=entry["precipitation_mm"],
            description=entry["description"]
        )
        for entry in raw_days
    ]


    response = WeatherResponse(
        location=location,
        latitude=lat,
        longitude=lon,
        days=weather_days
    )

    state["weather"] = response
    state["history"].append(
        f"Weather agent loaded weather for {location}: {days} days from {start_date}"
    )


    lines = [f"Погода в районе {location}:\n"]
    for d in weather_days:
        lines.append(
            f"{d.date}: {d.description}, "
            f"{d.temperature}°C, ветер {d.wind} м/с, "
            f"осадки {d.precipitation_mm} мм"
        )

    state["final_answer"] = "\n".join(lines)

    return state
