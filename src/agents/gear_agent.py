from langchain_core.output_parsers import PydanticOutputParser

from src.llm import get_llm
from src.schemas.state import AgentState
from src.schemas.schemas import GearResponse
from src.agents.weather_agent import weather_agent  # локальный вызов, безопасно


def gear_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state.get("query", "")

    trip = state.get("trip_dates")
    weather = state.get("weather")

    if not trip or not getattr(trip, "start_date", None) or not getattr(trip, "days", None) or not weather:
        try:
            state = weather_agent(state)
        except Exception as e:
            state.setdefault("history", []).append(f"gear_agent: weather_agent failed: {e}")
        trip = state.get("trip_dates")
        weather = state.get("weather")

    missing_info = False
    reason_list = []

    if not trip or not getattr(trip, "start_date", None) or not getattr(trip, "days", None):
        missing_info = True
        reason_list.append("даты похода (когда начинается и на сколько дней)")

    if not weather or not getattr(weather, "days", None) or len(getattr(weather, "days", [])) == 0:
        if not trip:
            missing_info = True
            reason_list.append("место/погоду для прогноза")

    if missing_info:
        ask = "Мне нужно немного уточнить, чтобы корректно подобрать снаряжение: "
        ask += ", ".join(reason_list)
        ask += ". Можешь, пожалуйста, сказать где и когда (например: «послезавтра на 3 дня в Красный Холм»)?"

        state["final_answer"] = ask
        state.setdefault("history", []).append("Gear agent asked for clarification about trip dates/location.")
        return state

    parser = PydanticOutputParser(pydantic_object=GearResponse)

    weather_summary = ""
    if weather and getattr(weather, "days", None):
        for d in weather.days:
            weather_summary += f"{d.date}: {d.description}, {d.temperature}°C, ветер {d.wind} м/с, осадки {d.precipitation_mm} мм\n"
    else:
        weather_summary = "Погодные данные отсутствуют."

    start_str = trip.start_date.isoformat() if getattr(trip, "start_date", None) else "?"
    days_num = trip.days if getattr(trip, "days", None) else "?"

    prompt = f"""
Ты — эксперт по подбору туристического снаряжения.
Задача: на основе запроса пользователя и данных о прогнозе/дате подобрать список предметов.

Пользовательский запрос:
{query}

Даты похода:
Старт: {start_str}
Длительность (дней): {days_num}

Погодные условия по дням:
{weather_summary}

Требования:
- Верни СТРОГО JSON, соответствующий Pydantic-схеме GearResponse.
- Для каждого предмета укажи name, weight_grams (в граммах, целое или дробное), reason — короткая причина.
- Включи необходимое снаряжение для дождя/ветра/холода, если прогноз это требует.

{parser.get_format_instructions()}
"""

    response = llm.invoke(prompt)
    try:
        gear_resp: GearResponse = parser.parse(response.content)
    except Exception as e:
        state.setdefault("history", []).append(f"Gear parser failed: {e}")
        fallback_text = "Не удалось получить структурированный список. Вот базовый набор: палатка, спальник, коврик, вода, еда, дождевик."
        state["final_answer"] = fallback_text
        return state

    state["gear"] = gear_resp
    state.setdefault("history", []).append("Gear agent selected equipment based on available data.")

    lines = ["Рекомендуемое снаряжение:\n"]
    for item in gear_resp.items:
        lines.append(f"- {item.name} ({item.weight_grams} г): {item.reason}")
    if getattr(gear_resp, "total_weight", None) is not None:
        lines.append(f"\nОбщий вес рюкзака: {gear_resp.total_weight} г")

    state["final_answer"] = "\n".join(lines)
    return state
