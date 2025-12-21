from typing import TypedDict, Optional, List, Dict, Any
from src.schemas.schemas import (
    WeatherResponse,
    GearResponse,
    TripDates,
)


class AgentState(TypedDict, total=False):
    query: str

    task_type: Optional[str]

    trip_dates: Optional[TripDates]
    location: Optional[str]
    coordinates: Optional[Dict[str, float]]

    weather: Optional[WeatherResponse]
    gear: Optional[GearResponse]
    route_info: Optional[Dict[str, Any]]

    memory: Optional[Dict[str, Any]]
    history: List[str]

    final_answer: Optional[str]