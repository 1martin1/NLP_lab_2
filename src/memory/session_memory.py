from typing import Dict
from src.schemas.state import AgentState


class SessionMemory:
    def __init__(self):
        self._store: Dict[str, AgentState] = {}

    def load(self, session_id: str) -> AgentState:
        return self._store.get(session_id)

    def save(self, session_id: str, state: AgentState):
        self._store[session_id] = state
