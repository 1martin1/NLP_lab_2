from src.schemas.state import AgentState


def initial_state(query: str, prev_state: AgentState | None = None) -> AgentState:
    if prev_state is None:
        return {
            "query": query,
            "history": [f"User: {query}"],
            "task_type": None,
            "location": None,
            "trip_dates": None,
            "weather": None,
            "gear": None,
            "route_info": None,
            "final_answer": None,
        }

    prev_state["query"] = query
    prev_state["history"].append(f"User: {query}")
    prev_state["final_answer"] = None
    prev_state["task_type"] = None

    return prev_state
