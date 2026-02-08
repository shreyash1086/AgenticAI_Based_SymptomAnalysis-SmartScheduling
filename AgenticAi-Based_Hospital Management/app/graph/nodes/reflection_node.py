from app.agents.reflection_agent import run_reflection_agent

def reflection_node(state):
    if state.get("conversation_state") == "EMERGENCY":
        return state

    # If previous reflection was only missing consent, and consent is now present, skip follow-up
    stm = state.get("stm", {})
    previous_reflection = stm.get("previous_reflection")
    intake = state["intake"]
    if previous_reflection and previous_reflection.get("missing_fields") == ["consent"] and getattr(intake, "consent", None) is not None:
        # All required info is now present, mark ready
        class DummyReflection:
            ready = True
            missing_fields = []
            follow_up_questions = []
        reflection = DummyReflection()
    else:
        reflection = run_reflection_agent(intake)

    stm["reflection_ready"] = reflection.ready
    stm["previous_reflection"] = {
        "ready": reflection.ready,
        "missing_fields": getattr(reflection, "missing_fields", []),
        "follow_up_questions": getattr(reflection, "follow_up_questions", [])
    }
    state["stm"] = stm
    state["reflection"] = reflection
    return state
