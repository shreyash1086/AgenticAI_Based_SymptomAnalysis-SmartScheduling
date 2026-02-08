from pydantic import BaseModel
from typing import List, Optional
from typing import Literal

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class IntakeOutput(BaseModel):
    symptoms: List[str]
    duration: Optional[str]
    severity_clues: List[str]
    medications: List[str]
    allergies: List[str]
    consent: Optional[bool]

class ReflectionOutput(BaseModel):
    ready: bool
    missing_fields: list[str]
    follow_up_questions: list[str]

class PlannerOutput(BaseModel):
    next_action: str
    task_list: list[str]
    reasoning: str

class TriageOutput(BaseModel):
    severity: str  # LOW | MODERATE | HIGH
    reasoning: str
    red_flags_detected: list[str]


class PlannerOutput(BaseModel):
    next_action: Literal["ask_followup", "proceed"]
    task_list: list[
        Literal[
            "triage",
            "safety_check",
            "specialty_mapping",
            "appointment_booking",
            "doctor_summary",
            "ask_followup"
        ]
    ]
    reasoning: str

class SafetyOutput(BaseModel):
    allowed: bool
    reason: str
    next_action: str

class SpecialtyOutput(BaseModel):
    specialty: str
    priority: str   # routine | urgent
    reasoning: str

class SchedulingOutput(BaseModel):
    doctor_name: str
    appointment_time: str
    location: str
    status: str

class CommunicationOutput(BaseModel):
    patient_message: str
    doctor_summary: str
    patient_checklist: list[str]
    alerts: list[str]
    next_steps: str

