def safety_router(state):
    if state.get("conversation_state") == "EMERGENCY":
        return "communication"
    return "continue"
