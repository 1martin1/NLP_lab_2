from src.llm import get_llm
from src.state import AgentState
from src.schemas import TripDates, WeatherForecastResponse
from src.tools.weather_api_tool import get_weather_forecast
from langchain_core.output_parsers import PydanticOutputParser


def weather_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state["query"]

    # ✅ Сначала вытаскиваем ДАТЫ ПОХОДА
    dates_parser = PydanticOutputParser(pydantic_object=TripDates)

    dates_prompt = f"""
Извлеки даты похода из запроса пользователя.

Верни ТОЛЬКО JSON:

{dates_parser.get_format_instructions()}

Запрос:
{query}
"""

    dates_response = llm.invoke(dates_prompt)
    trip = dates_parser.parse(dates_response.content)

    # ✅ Теперь вытаскиваем ГОРОД
    weather_parser = PydanticOutputParser(pydantic_object=WeatherForecastResponse)

    weather_prompt = f"""
Определи город похода.

Верни ТОЛЬКО JSON:

{weather_parser.get_format_instructions()}

Запрос:
{query}
"""

    weather_response = llm.invoke(weather_prompt)
    parsed = weather_parser.parse(weather_response.content)

    # ✅ ВЫЗОВ API
    forecast = get_weather_forecast(parsed.city, trip.days)

    state["weather_info"] = forecast
    state["history"].append(
        f"Weather forecast loaded for {parsed.city} on {trip.days} days"
    )

    # ✅ Человеческая сводка
    summary = []
    for day in forecast:
        summary.append(
            f"{day['date']}: {day['temperature']}°C, "
            f"ветер {day['wind']} м/с, "
            f"осадки {day['precipitation_mm']} мм, "
            f"{day['description']}"
        )

    state["final_answer"] = "Прогноз на дни похода:\n" + "\n".join(summary)

    return state
