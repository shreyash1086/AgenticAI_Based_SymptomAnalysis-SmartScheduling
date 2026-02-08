from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from app.config.database import Base


class PatientInteraction(Base):
    __tablename__ = "patient_interactions"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text, nullable=False)
    symptoms = Column(Text)
    severity = Column(String)
    specialty = Column(String)
    appointment_time = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    record_type = Column(String, default="raw")  # "raw" or "doctor_verified"
    source = Column(String, default="patient")   # "patient" or "doctor"
