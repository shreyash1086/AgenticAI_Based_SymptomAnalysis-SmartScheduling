from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.auth.dependencies import get_current_user, require_doctor
from app.config.database import get_db
from app.models import appointment as appointment_models
from app.auth.models import User
from app.services.doctor_queue_service import decrement_queue_after_completion

router = APIRouter()

@router.get("/appointments")
def get_doctor_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_doctor),
):
    appointments = db.query(appointment_models.Appointment).filter(
        appointment_models.Appointment.doctor_id == current_user.id
    ).all()
    return appointments

@router.put("/appointments/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_doctor),
):
    appointment = db.query(appointment_models.Appointment).filter(
        appointment_models.Appointment.id == appointment_id,
        appointment_models.Appointment.doctor_id == current_user.id
    ).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    if status not in ["SCHEDULED", "COMPLETED", "CANCELLED"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    appointment.status = status
    db.commit()
    db.refresh(appointment)
    if status in ["COMPLETED", "CANCELLED"]:
        decrement_queue_after_completion(db, appointment.doctor_id)
    return appointment
