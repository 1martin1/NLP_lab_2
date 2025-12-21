from src.graph import create_graph
from src.schemas.state_initializer import initial_state
from src.memory.session_memory import SessionMemory

memory = SessionMemory()
graph = create_graph()

session_id = "user_1"
result = None

while True:
    user_input = input("👤 User: ")
    if user_input.lower() in ("exit", "quit"):
        break

    prev_state = memory.load(session_id)
    state = initial_state(user_input, prev_state)

    result = graph.invoke(state)

    print("\n🤖 Assistant:")
    print(result["final_answer"])

    memory.save(session_id, result)

print(result["history"])