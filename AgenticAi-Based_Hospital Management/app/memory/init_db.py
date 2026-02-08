from app.config.database import engine
from app.memory.models import PatientInteraction

def init_db():
    PatientInteraction.metadata.create_all(bind=engine)
    print("✅ Tables created successfully")

if __name__ == "__main__":
    init_db()
