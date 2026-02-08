from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.appointment import Appointment
# from app.models.user_schemas import User
from app.memory.session_store import get_session_memory
from datetime import datetime
from app.services.doctor_queue_service import get_next_queue_position

router = APIRouter()


# Disabled: /chat/book-appointment endpoint removed per single booking authority rule
