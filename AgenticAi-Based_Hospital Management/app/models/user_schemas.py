from pydantic import BaseModel


class UserProfileResponse(BaseModel):
    id: int
    email: str
    full_name: str | None

    class Config:
        from_attributes = True
