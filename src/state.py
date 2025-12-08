from typing import TypedDict, List, Optional, Dict, Any


class AgentState(TypedDict):
    # Входной запрос пользователя
    query: str

    # Классификация от router-агента
    task_type: Optional[str]

    # Данные от агентов
    route_info: Optional[Dict[str, Any]]
    gear_list: Optional[List[str]]
    load_info: Optional[Dict[str, Any]]
    weather_info: Optional[Dict[str, Any]]

    # Память пользователя
    memory: Optional[Dict[str, Any]]

    # История диалога в рамках одной сессии
    history: List[str]

    # Финальный ответ пользователю
    final_answer: Optional[str]
