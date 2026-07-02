# src/schemas.py
"""Pydantic models: the shapes of data crossing the HTTP boundary."""

from datetime import datetime
from pydantic import BaseModel,EmailStr


class IncidentCreate(BaseModel):        # what the client SENDS
    service: str
    raw_log: str


class IncidentOut(BaseModel):           # what we SEND BACK
    id: int
    service: str
    severity: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}   # allow building from a SQLAlchemy object




class UserCreate(BaseModel):        # registration input
    email: EmailStr                 # EmailStr validates it's a real email format
    password: str


class UserOut(BaseModel):           # user data we send back (NO password!)
    id: int
    email: EmailStr
    role: str
    model_config = {"from_attributes": True}


class Token(BaseModel):             # login response
    access_token: str
    token_type: str = "bearer"
