from langchain_core.output_parsers import PydanticOutputParser

from src.llm import get_llm
from src.schemas.schemas import RouterResponse
from src.schemas.state import AgentState


def router_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state.get("query", "")
    history = state.get("history", [])

    parser = PydanticOutputParser(pydantic_object=RouterResponse)

    prompt = f"""
    Ты — агент-маршрутизатор.
    Твоя задача — определить основной тип задачи пользователя.
    
    Варианты:
    - gear — подбор снаряжения
    - load — расчет веса рюкзака
    - route — маршруты и треки
    - weather — погода и условия
    - general — общий вопрос или уточнение
    
    Правила:
    - Если пользователь просит посоветовать место, регион или маршрут — это route.
    - Если пользователь спрашивает о погоде, но НЕ указаны даты или место — это general.
    - Если пользователь задаёт абстрактный вопрос без конкретной цели — general.
    
    Верни СТРОГО JSON по схеме.
    
    История диалога:
    {history}
    
    Последнее сообщение:
    {query}
    
    {parser.get_format_instructions()}
    """

    response = llm.invoke(prompt)
    parsed = parser.parse(response.content)

    task = parsed.task_type.value

    location = state.get("location")
    trip_dates = state.get("trip_dates")

    if task == "weather":
        if not location or not trip_dates:
            task = "general"

    if task == "gear":
        if not location:
            task = "general"


    state["task_type"] = task
    state.setdefault("history", []).append(
        f"Router selected task type: {task}"
    )

    return state
