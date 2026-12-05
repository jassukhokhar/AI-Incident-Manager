# src/schemas.py
"""Pydantic models: the shapes of data crossing the HTTP boundary."""

from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field


class IncidentCreate(BaseModel):        # what the client SENDS
    service: str = Field(max_length=100)
    raw_log: str = Field(max_length=50_000)   # ~50 KB of logs is plenty; reject the rest


class IncidentOut(BaseModel):           # what we SEND BACK
    id: int
    sequential_id: int
    service: str
    severity: str
    status: str
    created_at: datetime
    owner: str | None = None

    model_config = {"from_attributes": True}   # allow building from a SQLAlchemy object

class IncidentDetailOut(BaseModel):     # the FULL incident (for the detail page)
    id: int
    sequential_id: int
    service: str
    severity: str
    status: str
    created_at: datetime
    owner: str | None = None
    raw_log: str | None = None
    analysis: dict | None = None        # {"pipeline": ..., "ai": ..., "deep_dive": ...}
    report: dict | None = None          # the final IncidentReport content
    memory_approved: bool = False
    can_review_memory: bool = False


class MemoryReview(BaseModel):
    approved: bool


Status = Literal["open", "investigating", "resolved", "closed"]

class IncidentStatusUpdate(BaseModel):   # what the client SENDS to change status
    status: Status


class ChatMessageCreate(BaseModel):
    # Cap chat input so a single request can't push a huge, expensive prompt
    # to the LLM (cost/DoS protection). ~4 KB is plenty for a question.
    text: str = Field(min_length=1, max_length=4_000)

class ChatMessageOut(BaseModel):
    id: int
    sender: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}

