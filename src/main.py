from src.agents.weather_agent import weather_agent

if __name__ == "__main__":
    state = {
        "query": "я иду в поход в Красный Холм, ленобласть с 21 декабря по 25.",
        "task_type": "weather",
        "route_info": None,
        "gear_list": None,
        "load_info": None,
        "weather_info": None,
        "memory": None,
        "history": [],
        "final_answer": None
    }

    result = weather_agent(state)
    print(result["final_answer"])
    print("HISTORY:", result["history"])
