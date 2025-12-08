from src.llm import get_llm
from src.state import AgentState
from src.schemas import RouteResponse
from src.tools.routes_tool import get_route_info
from langchain_core.output_parsers import PydanticOutputParser


def route_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state["query"]

    parser = PydanticOutputParser(pydantic_object=RouteResponse)

    prompt = f"""
Ты — агент по туристическим маршрутам.

Определи, о каком маршруте идёт речь, и верни данные строго в формате JSON.

{parser.get_format_instructions()}

Запрос пользователя:
{query}
"""

    response = llm.invoke(prompt)
    parsed = parser.parse(response.content)

    # ✅ Обращаемся к ЛОКАЛЬНОМУ TOOL
    local_route = get_route_info(parsed.name)

    if local_route:
        state["route_info"] = {
            "name": parsed.name,
            "distance_km": local_route["distance"],
            "elevation_m": local_route["elevation"],
            "difficulty": local_route["difficulty"]
        }
        state["history"].append(f"Route agent found local route: {parsed.name}")
    else:
        state["route_info"] = parsed.model_dump()
        state["history"].append(f"Route agent used LLM data for route: {parsed.name}")

    state["final_answer"] = (
        f"Маршрут: {state['route_info']['name']}\n"
        f"Длина: {state['route_info']['distance_km']} км\n"
        f"Набор высоты: {state['route_info']['elevation_m']} м\n"
        f"Сложность: {state['route_info']['difficulty']}"
    )

    return state
