from app.agents.communication_agent import run_communication_agent

def communication_node(state):
    if state.get("conversation_state") == "EMERGENCY":
        from app.models.schemas import CommunicationOutput
        state["communication"] = CommunicationOutput(
            message=(
                "🚨 This may be a medical emergency.\n\n"
                "Please seek immediate medical attention or call local emergency services.\n"
                "If you are in danger, do NOT wait for online consultation."
            ),
            emergency=True
        )
        return state

    appointment = state.get("appointment")
    if appointment is None:
        appointment = {}
    communication = run_communication_agent(
        intake=state.get("intake"),
        triage=state.get("triage"),
        specialty=state.get("specialty"),
        appointment=appointment,
        planner=state.get("planner")
    )
    state["communication"] = communication
    return state
