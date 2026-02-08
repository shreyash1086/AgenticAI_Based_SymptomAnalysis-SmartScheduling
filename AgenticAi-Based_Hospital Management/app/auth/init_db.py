from app.config.database import engine, Base
from app.auth.models import User
from app.models.appointment import Appointment
from app.models.verified_record import VerifiedMedicalRecord

Base.metadata.create_all(bind=engine)
print("✅ All tables created")
