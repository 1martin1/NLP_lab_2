from src.llm import get_llm
from src.state import AgentState
from langchain_core.output_parsers import PydanticOutputParser
from src.schemas import GearResponse




def gear_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    query = state["query"]

    parser = PydanticOutputParser(pydantic_object=GearResponse)

    prompt = f"""
    Ты — агент по подбору туристического снаряжения.
    Верни ответ строго в формате JSON.

    {parser.get_format_instructions()}

    Запрос:
    {query}
    """

    response = llm.invoke(prompt)
    parsed = parser.parse(response.content)
    gear_info = parsed.items
    gear_list = [item.name for item in gear_info]
    total_weight = sum(item.weight_grams for item in parsed.items)

    state["gear_list"] = gear_list
    state["load_info"] = gear_info
    state["history"].append("Gear agent selected equipment and calculated weight.")

    # Подготовка финального текста
    state["final_answer"] = (
        f"Рекомендуемое снаряжение:\n"
        f"{', '.join(gear_list)}\n\n"
        f"Общий вес рюкзака: {total_weight} г"
    )

    return state
