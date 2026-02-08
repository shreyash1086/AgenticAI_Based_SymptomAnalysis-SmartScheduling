from app.agents.triage_agent import run_triage_agent

def triage_node(state):
    triage = run_triage_agent(state["intake"])
    state["triage"] = triage
    return state
