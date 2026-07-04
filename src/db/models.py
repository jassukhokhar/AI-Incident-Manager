# src/db/models.py
"""SQLAlchemy models — the Python versions of our Phase 6 tables."""

from datetime import datetime
from sqlalchemy import String, Text, ForeignKey, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.database import Base

from pgvector.sqlalchemy import Vector


class User(Base):
    __tablename__ = "users"

    id:         Mapped[int]      = mapped_column(primary_key=True)
    email:      Mapped[str]      = mapped_column(String(255), unique=True)
    hashed_pw:  Mapped[str]      = mapped_column(String(255))
    role:       Mapped[str]      = mapped_column(String(20), default="viewer")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # 1:N — one user has many incidents
    incidents: Mapped[list["Incident"]] = relationship(back_populates="user")


class Incident(Base):
    __tablename__ = "incidents"

    id:         Mapped[int]           = mapped_column(primary_key=True)
    user_id:    Mapped[int]           = mapped_column(ForeignKey("users.id"))
    service:    Mapped[str]           = mapped_column(String(100))
    severity:   Mapped[str]           = mapped_column(String(20), default="UNKNOWN")
    status:     Mapped[str]           = mapped_column(String(20), default="open")
    raw_log:    Mapped[str | None]    = mapped_column(Text, nullable=True)
    analysis:   Mapped[dict | None]   = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime]      = mapped_column(DateTime, server_default=func.now())

    user:   Mapped["User"]            = relationship(back_populates="incidents")
    report: Mapped["Report | None"]   = relationship(back_populates="incident")


class Report(Base):
    __tablename__ = "reports"

    id:          Mapped[int]         = mapped_column(primary_key=True)
    incident_id: Mapped[int]         = mapped_column(ForeignKey("incidents.id"), unique=True)
    summary:     Mapped[str]         = mapped_column(Text)
    content:     Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at:  Mapped[datetime]    = mapped_column(DateTime, server_default=func.now())

    incident: Mapped["Incident"] = relationship(back_populates="report")
    embedding: Mapped[list[float] | None] = mapped_column(Vector(768),nullable=True)