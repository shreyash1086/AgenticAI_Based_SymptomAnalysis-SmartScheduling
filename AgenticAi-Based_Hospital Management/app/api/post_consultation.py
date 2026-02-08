from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session


from app.config.database import SessionLocal
from app.models.report_schemas import ReportUploadRequest
from app.models.verified_record import VerifiedMedicalRecord
from app.agents.report_analysis_agent import run_report_analysis_agent

router = APIRouter(prefix="/post-consultation")


@router.post("/upload-report")
def upload_final_report(
    request: ReportUploadRequest,
    # Replace with proper role guard if needed
):
    """
    Upload and analyze doctor-provided medical report.
    This is the ONLY source of truth for long-term records.
    """

    # 1️⃣ Analyze report
    analysis = run_report_analysis_agent(request.report_text)

    # 2️⃣ Persist verified data
    db: Session = SessionLocal()
    try:
        record = VerifiedMedicalRecord(
            user_id=user_id,
            appointment_id=request.appointment_id,
            diagnosis=analysis.diagnosis,
            confirmed_symptoms=", ".join(analysis.confirmed_symptoms),
            medications=", ".join(analysis.medications),
            follow_up_instructions=analysis.follow_up_instructions
        )
        db.add(record)
        db.commit()
        db.refresh(record)
    finally:
        db.close()

    return {
        "message": "Verified medical record stored successfully",
        "verified_record": analysis
    }
