from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.config.database import get_db
from app.auth.models import User
from app.auth.security import hash_password

router = APIRouter(prefix="/doctor", tags=["Doctor"])

class DoctorSignupRequest(BaseModel):
    email: str
    password: str
    name: str = None
    specialty: str = None
    phone: str = None
    experience_years: int = None

@router.post("/signup")
def doctor_signup(
    request: DoctorSignupRequest,
    db: Session = Depends(get_db)
):
    # Check if user already exists
    if db.query(User).filter(User.email == request.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_pw = hash_password(request.password)
    user = User(
        email=request.email,
        hashed_password=hashed_pw,
        full_name=request.name,
        role="doctor"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "full_name": user.full_name}
