from app.agents.specialty_agent import run_specialty_agent

def specialty_node(state):
    specialty = run_specialty_agent(
        state["intake"],
        state["triage"]
    )
    state["specialty"] = specialty
    return state
