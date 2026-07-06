# src/schemas.py
"""Pydantic models: the shapes of data crossing the HTTP boundary."""

from typing import Literal
from datetime import datetime
from pydantic import BaseModel,EmailStr,Field


class IncidentCreate(BaseModel):        # what the client SENDS
    service: str = Field(max_length=100)
    raw_log: str = Field(max_length=50_000)   # ~50 KB of logs is plenty; reject the rest


class IncidentOut(BaseModel):           # what we SEND BACK
    id: int
    service: str
    severity: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}   # allow building from a SQLAlchemy object

class IncidentDetailOut(BaseModel):     # the FULL incident (for the detail page)
    id: int
    service: str
    severity: str
    status: str
    created_at: datetime
    raw_log: str | None = None
    analysis: dict | None = None        # {"pipeline": ..., "ai": ..., "deep_dive": ...}
    report: dict | None = None          # the final IncidentReport content


Status = Literal["open", "investigating", "resolved", "closed"]

class IncidentStatusUpdate(BaseModel):   # what the client SENDS to change status
    status: Status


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

