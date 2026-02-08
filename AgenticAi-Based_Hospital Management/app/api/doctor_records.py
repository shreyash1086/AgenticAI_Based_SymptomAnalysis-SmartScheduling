from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_doctor
from app.models.verified_record import VerifiedRecord
from app.models.appointment import Appointment
from app.memory.memory_agent import store_ltm_summary
from app.config.database import get_db
from sqlalchemy.orm import Session
from app.models.user_schemas import User

router = APIRouter()

@router.post("/doctor/validate-record")
def validate_record(
    payload: dict,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db)
):
    appointment_id = payload.get("appointment_id")
    confirmed_symptoms = payload.get("confirmed_symptoms", [])
    diagnosis = payload.get("diagnosis", "")
    medications = payload.get("medications", [])
    follow_up_instructions = payload.get("follow_up_instructions", "")

    # Fetch appointment and STM data
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    patient_id = appointment.patient_id
    doctor_id = doctor.id

    # Create VerifiedRecord
    record = VerifiedRecord(
        patient_id=patient_id,
        doctor_id=doctor_id,
        appointment_id=appointment_id,
        confirmed_symptoms=confirmed_symptoms,
        diagnosis=diagnosis,
        medications=medications,
        follow_up_instructions=follow_up_instructions,
        date=appointment.date
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # Store summary in LTM
    summary = {
        "diagnosis": diagnosis,
        "key_symptoms": confirmed_symptoms,
        "date": appointment.date,
        "patient_id": patient_id
    }
    store_ltm_summary(summary, db)

    return {"success": True, "record_id": record.id}
