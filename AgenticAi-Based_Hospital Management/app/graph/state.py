from typing import TypedDict, Optional, Dict, Any, List

from app.models.schemas import (
    IntakeOutput,
    ReflectionOutput,
    PlannerOutput,
    TriageOutput,
    SpecialtyOutput,
    SchedulingOutput,
    CommunicationOutput,
    SafetyOutput,
)


class GraphState(TypedDict, total=False):
    # Request-level
    message: str
    session_id: str

    # Short-Term Memory (STM)
    stm: Dict[str, Any]

    # Agent outputs
    intake: IntakeOutput
    reflection: ReflectionOutput
    planner: PlannerOutput
    triage: TriageOutput
    safety: SafetyOutput
    specialty: SpecialtyOutput
    appointment: SchedulingOutput
    communication: CommunicationOutput

    # Long-Term Memory (LTM)
    ltm_saved: bool
