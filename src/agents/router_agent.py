from src.llm import get_llm
from src.state import AgentState
from src.schemas import RouterResponse
from langchain_core.output_parsers import PydanticOutputParser


def router_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state["query"]

    parser = PydanticOutputParser(pydantic_object=RouterResponse)

    prompt = f"""
Ты — агент-маршрутизатор походного помощника.
Твоя задача — определить тип запроса пользователя.

Возможные категории:
- gear — если вопрос про снаряжение, экипировку, рюкзак
- route — если вопрос про маршрут, расстояние, сложность
- load — если вопрос про физическую нагрузку, калории, усталость
- weather — если вопрос про погоду
- general — если ни одна категория не подходит

Верни ответ строго в формате JSON.

{parser.get_format_instructions()}

Запрос пользователя:
{query}
"""

    response = llm.invoke(prompt)
    parsed = parser.parse(response.content)

    state["task_type"] = parsed.task_type.value
    state["history"].append(f"Router classified task as: {parsed.task_type.value}")

    return state
