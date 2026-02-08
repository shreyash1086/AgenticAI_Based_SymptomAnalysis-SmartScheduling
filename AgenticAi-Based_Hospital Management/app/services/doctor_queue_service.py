from app.models.appointment import Appointment
from sqlalchemy.orm import Session

def get_next_queue_position(db: Session, doctor_id: int) -> int:
    count = db.query(Appointment).filter(Appointment.doctor_id == doctor_id, Appointment.status == "SCHEDULED").count()
    return count + 1


def decrement_queue_after_completion(db: Session, doctor_id: int):
    appointments = db.query(Appointment).filter(Appointment.doctor_id == doctor_id, Appointment.status == "SCHEDULED").order_by(Appointment.queue_position.asc()).all()
    for idx, appt in enumerate(appointments):
        appt.queue_position = idx + 1
    db.commit()
