from fastapi import APIRouter, Depends
import uuid
from sqlalchemy.orm import Session

from app.models.schemas import ChatRequest, SpecialtyOutput, SchedulingOutput
from app.graph.graph import compiled_graph
from app.auth.dependencies import require_patient, get_current_user_id
from app.config.database import SessionLocal
from app.memory.session_store import get_session_memory
from app.memory.set_session_memory import set_session_memory
from app.services.appointment_service import save_appointment
from app.api.response import success_response

router = APIRouter()


@router.post("/chat")
def chat_endpoint(
    request: ChatRequest,
    user_id: int = Depends(get_current_user_id)
):
    # -----------------------------
    # Session Handling
    # -----------------------------

    session_id = request.session_id
    if not session_id:
        # Auto-generate a session_id if not provided (for first message)
        session_id = str(uuid.uuid4())

    # 🔑 Load STM for this session
    stm = get_session_memory(session_id)

    # -----------------------------
    # Initial LangGraph State
    # -----------------------------
    initial_state = {
        "message": request.message,
        "session_id": session_id,
        "user_id": user_id,
        "stm": stm
    }

    # -----------------------------
    # Run LangGraph
    # -----------------------------
    final_state = compiled_graph.invoke(initial_state)

    # 🔴 Logic guard: force skip_reflection in booking/emergency flows
    chat_mode = final_state.get("chat_mode") or getattr(final_state.get("planner", None), "chat_mode", None)
    if chat_mode in ["BOOKING_FLOW", "EMERGENCY_FLOW"]:
        final_state["skip_reflection"] = True

    # -----------------------------
    # Attach booking_stage and doctor_options if present
    # -----------------------------
    if "planner" in final_state and hasattr(final_state["planner"], "booking_stage"):
        final_state["booking_stage"] = getattr(final_state["planner"], "booking_stage", None)
        final_state["doctor_options"] = getattr(final_state["planner"], "doctor_options", None)

    # -----------------------------
    # Auto-create appointment if scheduled
    # -----------------------------
    db: Session = SessionLocal()
    try:
            appointment_obj = None
            if (
                "specialty" in final_state and
                "scheduling" in final_state and
                "planner" in final_state and
                getattr(final_state["planner"], "next_action", None) == "confirm_booking"
            ):
                appointment_obj = save_appointment(
                    db=db,
                    patient_id=user_id,
                    scheduling=SchedulingOutput(**final_state["scheduling"])
                )
                final_state["appointment_created"] = True
                # Attach appointment details for frontend contract
                final_state["appointment"] = {
                    "id": appointment_obj.id,
                    "doctor_name": getattr(appointment_obj, "doctor_name", None),
                    "appointment_time": str(appointment_obj.appointment_time),
                    "queue_position": getattr(appointment_obj, "queue_position", None)
                }
            else:
                final_state["appointment_created"] = False
    finally:
        db.close()

    # -----------------------------
    # Attach identifiers for frontend
    # -----------------------------
    final_state["session_id"] = session_id
    final_state["user_id"] = user_id

    # -----------------------------
    # Conversation completion signaling
    # -----------------------------
    conversation_completed = False
    completion_reason = None

    # Case 1: Appointment booked
    if final_state.get("appointment_created"):
        conversation_completed = True
        completion_reason = "appointment_booked"


    # Case 2: Safety agent terminated the flow (e.g. emergency or consent required)
    elif "safety" in final_state:
        safety = final_state.get("safety")
        if safety and hasattr(safety, "allowed") and not safety.allowed:
            # If consent is missing, prompt for consent instead of ending conversation
            if getattr(safety, "next_action", None) == "request_consent":
                conversation_completed = False
                completion_reason = "awaiting_consent"
                # Add a clear consent request message
                final_state["message"] = "Before we can proceed, do you consent to continue with this medical assessment? Please reply 'I consent' or 'Yes' to continue."
            else:
                conversation_completed = True
                completion_reason = "emergency"

    # Case 3: Planner decided to ask follow-up
    elif "planner" in final_state:
        planner = final_state.get("planner")
        if planner and planner.next_action == "ask_followup":
            conversation_completed = False
            completion_reason = "awaiting_user"

    # Attach flags
    final_state["conversation_completed"] = conversation_completed
    final_state["completion_reason"] = completion_reason

    # Persist STM after graph execution
    if "stm" in final_state:
        set_session_memory(session_id, final_state["stm"])

    return success_response(
        data=final_state,
        message="Chat processed successfully"
    )
