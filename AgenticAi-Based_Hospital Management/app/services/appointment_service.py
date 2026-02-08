
from sqlalchemy.orm import Session
from app.models.appointment import Appointment
from app.models.schemas import SpecialtyOutput, SchedulingOutput
from app.services.doctor_queue_service import get_next_queue_position


def save_appointment(
    db: Session,
    patient_id: int,
    scheduling: 'SchedulingOutput',
):
    """
    The ONLY place where appointments are created.
    Must be called ONLY from scheduling_node.
    """

    # 1. Validate inputs
    if not getattr(scheduling, 'doctor_id', None):
        raise ValueError("doctor_id is required")

    # 2. Lock queue for this doctor (transaction safety)
    existing = (
        db.query(Appointment)
        .filter(
            Appointment.doctor_id == scheduling.doctor_id,
            Appointment.status == "SCHEDULED"
        )
        .with_for_update()
        .count()
    )

    queue_position = existing + 1

    # 3. Create appointment
    appointment = Appointment(
        patient_id=patient_id,
        doctor_id=scheduling.doctor_id,
        specialty=scheduling.specialty,
        appointment_time=scheduling.appointment_time,
        status="SCHEDULED",
        queue_position=queue_position,
        priority=getattr(scheduling, 'priority', None),
    )

    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    return appointment
