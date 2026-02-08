from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.config.database import get_db
from app.auth.models import User
from app.auth.security import verify_password
from app.auth.jwt import create_access_token

router = APIRouter(prefix="/doctor", tags=["Doctor"])

class DoctorSigninRequest(BaseModel):
    email: str
    password: str

@router.post("/signin")
def doctor_signin(
    request: DoctorSigninRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    access_token = create_access_token({"user_id": user.id, "role": "doctor"})
    return {"access_token": access_token, "user": {"id": user.id, "full_name": user.full_name}}
