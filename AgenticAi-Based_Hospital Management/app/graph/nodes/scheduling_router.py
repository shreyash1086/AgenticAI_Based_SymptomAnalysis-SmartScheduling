def scheduling_router(state):
    planner = state.get("planner")

    if planner and planner.next_action == "confirm_booking":
        return "scheduling"

    return "communication"
