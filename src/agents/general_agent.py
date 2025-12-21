from src.llm import get_llm
from src.schemas.state import AgentState


def general_agent(state: AgentState) -> AgentState:
    llm = get_llm()

    history_text = "\n".join(state.get("history", []))

    system_prompt = """
    Ты — интеллектуальный помощник по походам и туризму.
    
    Твоя роль:
    - вести дружелюбный диалог
    - помогать пользователю сформулировать запрос
    - работать ТОЛЬКО в походной тематике
    
    Ты умеешь:
    - подсказывать, чем можешь помочь
    - задавать уточняющие вопросы
    - объяснять, какую информацию нужно предоставить
    
    Ты НЕ должен:
    - вызывать инструменты
    - рассчитывать погоду или маршруты
    - подбирать снаряжение напрямую
    - придумывать факты
    
    Если запрос слишком общий (например: "Я иду в поход"):
    - объясни, чем ты можешь помочь
    - задай 2–3 уточняющих вопроса
    
    Отвечай обычным текстом, без JSON.
    """

    user_prompt = f"""
    История диалога:
    {history_text}
    
    Сообщение пользователя:
    {state['query']}
    """

    response = llm.invoke([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ])

    answer = response.content.strip()

    state.setdefault("history", [])
    state["history"].append(f"User: {state['query']}")
    state["history"].append(f"Assistant: {answer}")

    state["final_answer"] = answer

    return state
