from app.agents.scheduling_agent import run_scheduling_agent

def scheduling_node(state):
    planner = state.get("planner")

    # 🚫 HARD GATE
    if not planner or getattr(planner, 'next_action', None) != "confirm_booking":
        return state

    # Only now scheduling is allowed
    scheduling = run_scheduling_agent(
        specialty=state["specialty"],
        priority=state["triage"].severity
    )
    state["scheduling"] = scheduling
    return state
