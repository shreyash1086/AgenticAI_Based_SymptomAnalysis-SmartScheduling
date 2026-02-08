from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import SessionLocal

from app.models.appointment import Appointment
from app.models.appointment_schemas import AppointmentCreateRequest, AppointmentResponse
from app.agents.scheduling_agent import run_scheduling_agent
from app.models.schemas import SpecialtyOutput
from app.api.response import success_response
from app.auth.dependencies import get_current_user_id

router = APIRouter(prefix="/appointments", tags=["appointments"])




# POST /appointments is disabled: only chat flow allowed
@router.post("/", status_code=status.HTTP_405_METHOD_NOT_ALLOWED)
def create_appointment():
    raise HTTPException(status_code=405, detail="Booking only allowed via chat")

@router.get("")
def list_my_appointments(
    user_id: int = Depends(get_current_user_id)
):
    db = SessionLocal()
    try:
        appointments = (
            db.query(Appointment)
            .filter(Appointment.patient_id == user_id)
            .order_by(Appointment.created_at.desc())
            .all()
        )
        return success_response(
            data=appointments,
            message="Appointments fetched successfully"
        )
    finally:
        db.close()


@router.get("/{appointment_id}")
def get_appointment(
    appointment_id: int,
    user_id: int = Depends(get_current_user_id)
):
    db = SessionLocal()
    try:
        appointment = (
            db.query(Appointment)
            .filter(
                Appointment.id == appointment_id,
                Appointment.patient_id == user_id
            )
            .first()
        )

        if not appointment:
            return success_response(
                data=None,
                message="Appointment not found"
            )

        return success_response(
            data=appointment,
            message="Appointment fetched successfully"
        )
    finally:
        db.close()
