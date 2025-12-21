from enum import Enum

from pydantic import BaseModel, Field
from typing import List, Optional

from datetime import date

class GearItem(BaseModel):
    name: str
    weight_grams: float
    reason: str

class GearResponse(BaseModel):
    items: List[GearItem]
    total_weight: float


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


class TripDates(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    days: Optional[int] = None


class WeatherDay(BaseModel):
    date: str = Field(..., description="Дата в формате YYYY-MM-DD")
    temperature: Optional[float] = Field(None, description="Средняя температура (°C)")
    wind: Optional[float] = Field(None, description="Средняя скорость ветра (м/с)")
    precipitation_mm: Optional[float] = Field(None, description="Суммарные осадки за сутки (мм)")
    description: str = Field(..., description="Погодное описание")


class WeatherResponse(BaseModel):
    location: str = Field(..., description="Название места, которое запросил пользователь")
    latitude: float = Field(..., description="Широта")
    longitude: float = Field(..., description="Долгота")
    days: List[WeatherDay] = Field(..., description="Список погодных данных по дням похода")
