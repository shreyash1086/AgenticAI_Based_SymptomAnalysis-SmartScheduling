from fastapi import APIRouter
from app.models.schemas import ChatRequest
from app.graph.graph import compiled_graph
import uuid

router = APIRouter(prefix="/input")


@router.post("/voice")
def voice_input(transcribed_text: str):
    """
    Mock Speech-to-Text endpoint.
    Accepts already-transcribed text.
    """

    session_id = str(uuid.uuid4())

    state = {
        "message": transcribed_text,
        "session_id": session_id
    }

    result = compiled_graph.invoke(state)
    result["session_id"] = session_id
    result["input_type"] = "voice"

    return result

@router.post("/report")
def report_input(extracted_text: str):
    """
    Mock OCR endpoint.
    Accepts text extracted from medical reports.
    """

    session_id = str(uuid.uuid4())

    state = {
        "message": extracted_text,
        "session_id": session_id
    }

    result = compiled_graph.invoke(state)
    result["session_id"] = session_id
    result["input_type"] = "report"

    return result
