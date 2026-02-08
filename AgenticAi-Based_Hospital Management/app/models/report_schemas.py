from pydantic import BaseModel
from typing import List


class ReportUploadRequest(BaseModel):
    appointment_id: int
    report_text: str


class ReportAnalysisOutput(BaseModel):
    diagnosis: str
    confirmed_symptoms: List[str]
    medications: List[str]
    follow_up_instructions: str
