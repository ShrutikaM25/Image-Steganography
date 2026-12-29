from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID

# User schemas
class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: UUID
    email: str
    username: str
    created_at: datetime

    class Config:
        from_attributes = True

# Token schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Job schemas
class JobCreate(BaseModel):
    job_type: str  # encode/decode
    algorithm: str = "lsb"
    file_type: str  # image/video/audio

class JobResponse(BaseModel):
    id: UUID
    user_id: UUID
    job_type: str
    status: str
    file_url: Optional[str]
    output_url: Optional[str]
    algorithm: str
    file_type: str
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

class JobUpdate(BaseModel):
    status: str
    output_url: Optional[str] = None
    error_message: Optional[str] = None
