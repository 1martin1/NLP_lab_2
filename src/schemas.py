from enum import Enum

from pydantic import BaseModel
from typing import List, Optional

from datetime import date

class GearItem(BaseModel):
    name: str
    weight_grams: int
    reason: str


class GearResponse(BaseModel):
    items: List[GearItem]

class TaskType(str, Enum):
    gear = "gear"
    route = "route"
    load = "load"
    weather = "weather"
    general = "general"


class RouterResponse(BaseModel):
    task_type: TaskType

class RouteResponse(BaseModel):
    name: str
    distance_km: float
    elevation_m: int
    difficulty: str
    description: Optional[str] = None

class WeatherDay(BaseModel):
    date: date
    temperature: float
    wind: float
    precipitation_mm: float
    description: str


class WeatherForecastResponse(BaseModel):
    city: str
    days: list[WeatherDay]

class TripDates(BaseModel):
    start_date: date
    days: int

