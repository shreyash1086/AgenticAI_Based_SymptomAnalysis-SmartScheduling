from app.agents.planner_agent import run_planner_agent

def planner_node(state):
    if state.get("conversation_state") == "EMERGENCY":
        return state  # planner is bypassed

    triage = state.get("triage")
    triage_completed = bool(triage)
    booking_confirmed = bool(getattr(state.get("intake", {}), "booking_confirmed", False))

    planner = run_planner_agent(
        state["intake"],
        state["reflection"],
        triage_completed=triage_completed,
        booking_confirmed=booking_confirmed,
        triage=triage
    )
    state["planner"] = planner
    return state
