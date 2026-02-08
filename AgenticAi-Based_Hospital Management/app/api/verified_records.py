from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.verified_record import VerifiedMedicalRecord
from app.auth.dependencies import get_current_user, require_doctor

router = APIRouter(
    prefix="/verified-medical-records",
    tags=["Verified Medical Records"]
)


# GET: patient and doctor allowed
@router.get("/")
def get_verified_medical_records(
    db: Session = Depends(get_db),
    user = Depends(get_current_user),
):
    records = (
        db.query(VerifiedMedicalRecord)
        .filter(VerifiedMedicalRecord.user_id == user.id)
        .order_by(VerifiedMedicalRecord.created_at.desc())
        .all()
    )
    return records

# POST/PUT/DELETE: doctor only
@router.post("/")
def create_verified_medical_record(
    db: Session = Depends(get_db),
    doctor = Depends(require_doctor),
    payload: dict = None
):
    # Only doctor can create
    # ...implementation...
    return {"error": "Not implemented. Only doctors can create records."}

@router.put("/{record_id}")
def update_verified_medical_record(
    record_id: int,
    db: Session = Depends(get_db),
    doctor = Depends(require_doctor),
    payload: dict = None
):
    # Only doctor can update
    # ...implementation...
    return {"error": "Not implemented. Only doctors can update records."}

@router.delete("/{record_id}")
def delete_verified_medical_record(
    record_id: int,
    db: Session = Depends(get_db),
    doctor = Depends(require_doctor)
):
    # Only doctor can delete
    # ...implementation...
    return {"error": "Not implemented. Only doctors can delete records."}
