from langgraph.graph import StateGraph, END

from app.graph.state import GraphState
from app.graph.nodes.intake_node import intake_node
from app.graph.nodes.reflection_node import reflection_node
from app.graph.nodes.planner_node import planner_node
from app.graph.nodes.triage_node import triage_node
from app.graph.nodes.safety_node import safety_node
from app.graph.nodes.specialty_node import specialty_node
from app.graph.nodes.scheduling_node import scheduling_node
from app.graph.nodes.communication_node import communication_node
from app.graph.nodes.memory_node import memory_node


graph = StateGraph(GraphState)

# -----------------------------
# Nodes
# -----------------------------
graph.add_node("intake", intake_node)
graph.add_node("reflection", reflection_node)
graph.add_node("planner", planner_node)
graph.add_node("triage", triage_node)
graph.add_node("safety", safety_node)
graph.add_node("specialty", specialty_node)
graph.add_node("scheduling", scheduling_node)
graph.add_node("communication", communication_node)
graph.add_node("memory", memory_node)

# -----------------------------
# Entry Point
# -----------------------------
graph.set_entry_point("intake")

# -----------------------------

# -----------------------------
# Intake Routing
# -----------------------------
def intake_router(state):
    intake = state.get("intake")
    if not intake:
        return END
    # Route to reflection if symptoms are present
    if getattr(intake, "symptoms", None) and len(intake.symptoms) > 0:
        return "reflection"
    return END

graph.add_conditional_edges("intake", intake_router)
graph.add_edge("reflection", "planner")

# -----------------------------

# Planner Routing
# -----------------------------
def planner_router(state):
    if state.get("conversation_state") == "EMERGENCY":
        return "communication"
    planner = state.get("planner")
    if planner and getattr(planner, "next_action", None) == "proceed":
        return "triage"
    return END

graph.add_conditional_edges("planner", planner_router)

# -----------------------------
## Removed stray function definition and incomplete graph.add_conditional_edges call

# Safety Routing
# -----------------------------
graph.add_edge("triage", "safety")
def safety_router(state):
    if state.get("conversation_state") == "EMERGENCY":
        return "communication"
    safety = state.get("safety")
    if safety and safety.allowed:
        return "specialty"
    return END
graph.add_conditional_edges("safety", safety_router)

# -----------------------------

# Remaining Flow
# -----------------------------
def scheduling_router(state):
    if getattr(state.get("intake", {}), "booking_confirmed", False):
        return "scheduling"
    return "communication"

graph.add_conditional_edges("specialty", scheduling_router)
graph.add_edge("scheduling", "communication")
graph.add_edge("communication", "memory")
graph.add_edge("memory", END)

compiled_graph = graph.compile()
