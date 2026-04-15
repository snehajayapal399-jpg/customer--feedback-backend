from pydantic import BaseModel
from typing import Optional

class SignupRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class EmployeeOut(BaseModel):
    id: int
    username: str
    email: str
    role: str

    class Config:
        from_attributes = True
class FeedbackSchema(BaseModel):
    name: str
    email: str
    rating: str
    category: str
    message: str
    image_url: Optional[str] = None