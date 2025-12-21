import json
from datetime import datetime

from langchain_core.output_parsers import PydanticOutputParser

from src.llm import get_llm
from src.schemas.state import AgentState
from src.schemas.schemas import TripDates


def context_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state["query"]

    if state.get("trip_dates") is None:
        parser = PydanticOutputParser(pydantic_object=TripDates)
        today = datetime.now().date().isoformat()

        prompt = f"""
        Определи даты похода из запроса.
        Используй относительные выражения относительно {today}.
        Если дат нет — верни null.
        
        Верни ТОЛЬКО JSON.
        {parser.get_format_instructions()}
        
        Запрос:
        {query}
        """
        raw = llm.invoke(prompt)
        try:
            dates = parser.parse(raw.content)
            if dates.start_date:
                state["trip_dates"] = dates
                state["history"].append(f"[context] extracted dates: {dates}")
        except Exception:
            pass

    if state.get("location") is None or state.get("task_type") == "route":
        prompt = f"""
        Определи место похода (город, регион, область).
        Если не указано — верни null.
        
        Верни JSON вида:
        {{"location": "..."}}
        
        Запрос:
        {query}
        
        Если в запросе пользователь ссылается на предложенный ему заранее маршрут, то следует проверить историю на
        наличие там локации предложенной нами, наши ответы касательно маршрута начинаются с фразы: "Route agent used LLM data for route:"
        
        История диалога:
        {state["history"]}
        
        ВАЖНО!!! "location" должно быть ближайшим населенным пунктом к месту проведению похода!
        """
        raw = llm.invoke(prompt)
        try:
            location = json.loads(raw.content).get("location")
            if location:
                state["location"] = location
                state["history"].append(f"[context] extracted location: {location}")
        except Exception:
            pass

    return state
