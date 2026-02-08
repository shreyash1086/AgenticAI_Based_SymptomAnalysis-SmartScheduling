from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import SessionLocal

from app.auth.models import User
from app.api.response import success_response

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def get_my_profile(
    # Replace with proper role guard if needed
):
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            return success_response(
                data=None,
                message="User not found"
            )

        return success_response(
            data=user,
            message="User profile fetched successfully"
        )
    finally:
        db.close()
