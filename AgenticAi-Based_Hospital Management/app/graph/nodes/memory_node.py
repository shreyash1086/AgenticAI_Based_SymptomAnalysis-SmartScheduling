from app.config.database import SessionLocal
from app.memory.memory_agent import save_interaction

def memory_node(state):
    # Only write memory if conversation is completed
    if state.get("conversation_state") != "COMPLETED":
        return state

    summary = {
        "symptoms": state.get("intake"),
        "severity": state.get("triage", {}).get("severity") if state.get("triage") else None,
        "specialty": state.get("specialty", {}).get("specialty") if state.get("specialty") else None,
        "appointment_time": (
            state.get("scheduling", {}).get("appointment_time")
            if state.get("scheduling") else None
        ),
    }

    from app.memory.memory_agent import save_to_long_term_memory
    save_to_long_term_memory(summary)
    return state
