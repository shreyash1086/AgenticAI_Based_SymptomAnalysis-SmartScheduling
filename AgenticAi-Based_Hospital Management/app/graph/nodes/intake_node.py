from app.agents.intake_agent import run_intake_agent
from app.memory.merge_utils import merge_intake
from dataclasses import asdict

def intake_node(state):
    # Initialize STM if missing
    stm = state.get("stm", {})

    raw_intake = run_intake_agent(state["message"])

    previous_intake = stm.get("intake")
    merged_intake = merge_intake(previous_intake, raw_intake)

    # Update STM
    stm["intake"] = merged_intake.__dict__

    state["stm"] = stm
    state["intake"] = merged_intake

    return state
