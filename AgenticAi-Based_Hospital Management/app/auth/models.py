from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.config.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(String, default="patient")  # 'doctor' or 'patient'
    created_at = Column(DateTime, default=datetime.utcnow)
