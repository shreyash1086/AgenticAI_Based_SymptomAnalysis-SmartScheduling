
from sqlalchemy.orm import Session
from app.memory.models import PatientInteraction

# Legacy function for backward compatibility
def save_interaction(db: Session, message: str, user_id: int, symptoms: str, severity: str, specialty: str, appointment_time: str):
    record = PatientInteraction(
        message=message,
        patient_id=user_id,
        symptoms=symptoms,
        severity=severity,
        specialty=specialty,
        appointment_time=appointment_time
    )
    db.add(record)
    db.commit()



# After doctor validation, store summarized medical history in long-term memory
def store_ltm_summary(summary: dict, db: Session):
    # summary: {diagnosis, key_symptoms, date, patient_id}
    from app.memory.models import PatientInteraction
    record = PatientInteraction(
        message=f"Doctor-validated: {summary.get('diagnosis')}",
        symptoms=','.join(summary.get('key_symptoms', [])),
        severity="doctor-validated",
        specialty=summary.get('diagnosis', ''),
        appointment_time=str(summary.get('date')),
        patient_id=summary.get('patient_id')
    )
    db.add(record)
    db.commit()
