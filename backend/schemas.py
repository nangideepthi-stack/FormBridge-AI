from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    preferred_language: str = "en"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    preferred_language: str

    model_config = {"from_attributes": True}


class AnalyzeRequest(BaseModel):
    language: str = "en"
    consent: bool


class FieldUpdate(BaseModel):
    value: str = Field(max_length=5000)


class DocumentUpdate(BaseModel):
    available: bool


class VoiceRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    form_id: Optional[int] = None
    language: str = "en"
