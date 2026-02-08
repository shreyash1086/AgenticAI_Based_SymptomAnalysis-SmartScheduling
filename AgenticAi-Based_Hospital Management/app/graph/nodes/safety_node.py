from app.agents.safety_agent import run_safety_agent

def safety_node(state):
    safety = run_safety_agent(
        state["intake"],
        state["triage"]
    )
    state["safety"] = safety
    return state
