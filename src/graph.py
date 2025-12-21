from langgraph.graph import StateGraph, END

from src.agents.context_agent import context_agent
from src.schemas.state import AgentState

from src.agents.route_agent import route_agent
from src.agents.general_agent import general_agent
from src.agents.router_agent import router_agent
from src.agents.weather_agent import weather_agent
from src.agents.gear_agent import gear_agent



def route_from_router(state: AgentState):
    task = state.get("task_type")

    if task == "general":
        return "general_agent"
    if task == "weather":
        return "weather_agent"
    if task == "route":
        return "route_agent"
    if task == "gear":
        return "gear_agent"

    return "general_agent"


def create_graph():
    graph = StateGraph(AgentState)

    graph.add_node("context_agent", context_agent)
    graph.add_node("router_agent", router_agent)
    graph.add_node("general_agent", general_agent)
    graph.add_node("weather_agent", weather_agent)
    graph.add_node("route_agent", route_agent)
    graph.add_node("gear_agent", gear_agent)

    graph.set_entry_point("context_agent")

    graph.add_edge("context_agent", "router_agent")

    graph.add_conditional_edges(
        "router_agent",
        route_from_router,
        {
            "general_agent": "general_agent",
            "weather_agent": "weather_agent",
            "route_agent": "route_agent",
            "gear_agent": "gear_agent",
            END: END,
        },
    )

    graph.add_edge("general_agent", END)
    graph.add_edge("weather_agent", END)
    graph.add_edge("route_agent", END)
    graph.add_edge("gear_agent", END)

    return graph.compile()