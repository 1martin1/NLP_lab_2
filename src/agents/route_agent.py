from src.llm import get_llm
from src.schemas.state import AgentState
from src.schemas.schemas import RouteResponse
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

    state["route_info"] = parsed.model_dump()
    state["history"].append(f"Route agent used LLM data for route: {parsed.name}")

    state["final_answer"] = (
        f"Маршрут: {state['route_info']['name']}\n"
        f"Длина: {state['route_info']['distance_km']} км\n"
        f"Набор высоты: {state['route_info']['elevation_m']} м\n"
        f"Сложность: {state['route_info']['difficulty']}"
    )

    return state
