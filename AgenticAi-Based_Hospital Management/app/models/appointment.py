from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from datetime import datetime
from app.config.database import Base

class Appointment(Base):
        created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
        __tablename__ = "appointments"

        id = Column(Integer, primary_key=True)
        patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
        doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False)

        appointment_time = Column(DateTime(timezone=True), nullable=False)
        status = Column(Enum("SCHEDULED", "COMPLETED", "CANCELLED", name="appointment_status"), nullable=False)
        queue_position = Column(Integer)
        specialty = Column(String)
        priority = Column(Enum("LOW", "MEDIUM", "HIGH", "CRITICAL", name="appointment_priority"))
