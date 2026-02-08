from pydantic import BaseModel


class AppointmentCreateRequest(BaseModel):
    specialty: str


class AppointmentResponse(BaseModel):
    id: int
    specialty: str
    doctor_id: int
    appointment_time: str
    status: str

    class Config:
        from_attributes = True
