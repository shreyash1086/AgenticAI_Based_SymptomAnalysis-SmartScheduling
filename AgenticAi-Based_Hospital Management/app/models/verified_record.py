from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum
from datetime import datetime
from app.config.database import Base


class VerifiedMedicalRecord(Base):
    __tablename__ = "verified_medical_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    appointment_id = Column(
        Integer,
        ForeignKey("appointments.id"),
        nullable=True
    )
    diagnosis = Column(String, nullable=False)
    confirmed_symptoms = Column(Text)
    medications = Column(Text)
    follow_up_instructions = Column(Text)
    verification_status = Column(Enum("UNVERIFIED", "PENDING_DOCTOR_REVIEW", "VERIFIED", name="verification_status_enum"), default="UNVERIFIED")
    created_at = Column(DateTime, default=datetime.utcnow)
