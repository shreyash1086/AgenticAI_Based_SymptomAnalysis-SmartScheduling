# app/memory/session_store.py

# In-memory session store (per process)

import time
from datetime import datetime

SESSION_MEMORY: dict[str, dict] = {}
SESSION_TTL_SECONDS = 30 * 60  # 30 minutes

class SessionExpiredError(Exception):
    pass


def get_session_memory(session_id: str) -> dict:
    """
    Returns mutable STM dict for a session.
    Creates one if it doesn't exist, with canonical contract.
    Enforces TTL.
    """
    now = time.time()
    session = SESSION_MEMORY.get(session_id)
    if session:
        last_updated = session.get("last_updated", now)
        if now - last_updated > SESSION_TTL_SECONDS:
            # print(f"[SessionStore] Session expired: {session_id}")  # Commented out
            del SESSION_MEMORY[session_id]
            raise SessionExpiredError()
        session["last_updated"] = now
        # print(f"[SessionStore] Loaded existing session: {session_id}")  # Commented out
        return session

    # Create canonical STM
    session = {
        "session_id": session_id,
        "created_at": datetime.now(),
        "last_updated": now,
        "intake": None,
        "triage": None,
        "specialty": None,
        "planner": None,
        "scheduling": None,
        "conversation_state": "OPEN",
    }
    SESSION_MEMORY[session_id] = session
    # print(f"[SessionStore] Created new session: {session_id}")  # Commented out
    return session
