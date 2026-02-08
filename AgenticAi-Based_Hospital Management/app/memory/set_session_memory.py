from .session_store import SESSION_MEMORY

def set_session_memory(session_id: str, stm: dict):
    """
    Save STM dict for a session (in-memory).
    """
    SESSION_MEMORY[session_id] = stm
