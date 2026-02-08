def planner_router(state):
    planner = state.get("planner")

    if not planner:
        return "communication"

    if planner.next_action == "ask_followup":
        state["conversation_state"] = "WAITING_FOR_USER"
        return "communication"

    if planner.next_action == "request_booking_confirmation":
        state["conversation_state"] = "WAITING_FOR_USER"
        return "communication"

    if planner.next_action == "confirm_booking":
        return "scheduling"

    # info-only response
    state["conversation_state"] = "COMPLETED"
    return "communication"
