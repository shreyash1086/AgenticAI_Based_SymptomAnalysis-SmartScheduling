def reflection_router(state):
    if state.get("conversation_state") in ["EMERGENCY", "WAITING_FOR_USER"]:
        return "planner"
    return "reflection"
