from app.config.database import engine, Base

# Import ALL models so SQLAlchemy registers them
from app.auth.models import User
from app.models.appointment import Appointment
from app.models.verified_record import VerifiedMedicalRecord


def create_all_tables():
    print("Creating all database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created successfully")


if __name__ == "__main__":
    create_all_tables()
