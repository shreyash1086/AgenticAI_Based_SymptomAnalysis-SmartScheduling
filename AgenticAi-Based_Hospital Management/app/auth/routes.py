from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.config.database import SessionLocal
from app.auth.models import User
from app.auth.security import hash_password, verify_password
from app.auth.jwt import create_access_token
from app.auth.schemas import SignupRequest, LoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup")
def signup(request: SignupRequest):
    db: Session = SessionLocal()

    if db.query(User).filter(User.email == request.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    try:
        user = User(
            email=request.email,
            hashed_password=hash_password(request.password),
            full_name=request.full_name
        )
    except ValueError as e:
        db.close()
        raise HTTPException(status_code=400, detail=str(e))

    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()

    return {"message": "User created successfully"}


@router.post("/login")
def login(request: LoginRequest):
    print("PASSWORD LENGTH:", len(request.password.encode("utf-8")))  # Sanity check
    db: Session = SessionLocal()

    user = db.query(User).filter(User.email == request.email).first()

    if not user or not verify_password(request.password, user.hashed_password):
        db.close()
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"user_id": user.id, "role": user.role})
    db.close()

    return {
        "access_token": token,
        "token_type": "bearer"
    }