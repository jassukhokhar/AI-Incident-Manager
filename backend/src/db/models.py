# src/db/models.py
"""SQLAlchemy models for the Enterprise AI Incident Manager."""

from datetime import datetime
from sqlalchemy import String, Text, ForeignKey, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.database import Base
from pgvector.sqlalchemy import Vector

class Organization(Base):
    __tablename__ = "organizations"

    # Multi-tenancy support. Every SaaS needs organizations/workspaces.
    id:          Mapped[int]      = mapped_column(primary_key=True)
    name:        Mapped[str]      = mapped_column(String(255))
    created_at:  Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    users:       Mapped[list["User"]] = relationship(back_populates="organization")
    incidents:   Mapped[list["Incident"]] = relationship(back_populates="organization")


class User(Base):
    __tablename__ = "users"

    id:              Mapped[int]      = mapped_column(primary_key=True)
    # Nullable for now to prevent breaking existing data, but in prod every user needs an org.
    organization_id: Mapped[int | None] = mapped_column(ForeignKey("organizations.id"), nullable=True) 
    email:           Mapped[str]      = mapped_column(String(255), unique=True)
    hashed_pw:       Mapped[str]      = mapped_column(String(255))
    role:            Mapped[str]      = mapped_column(String(20), default="viewer")
    created_at:      Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    organization: Mapped["Organization | None"] = relationship(back_populates="users")
    incidents:    Mapped[list["Incident"]] = relationship(back_populates="user")


class Incident(Base):
    __tablename__ = "incidents"

    id:              Mapped[int]           = mapped_column(primary_key=True)
    organization_id: Mapped[int | None]    = mapped_column(ForeignKey("organizations.id"), nullable=True)
    user_id:         Mapped[int]           = mapped_column(ForeignKey("users.id"))
    service:         Mapped[str]           = mapped_column(String(100))
    severity:        Mapped[str]           = mapped_column(String(20), default="UNKNOWN")
    status:          Mapped[str]           = mapped_column(String(20), default="open")
    raw_log:         Mapped[str | None]    = mapped_column(Text, nullable=True)
    analysis:        Mapped[dict | None]   = mapped_column(JSONB, nullable=True)
    created_at:      Mapped[datetime]      = mapped_column(DateTime, server_default=func.now())

    organization:    Mapped["Organization | None"] = relationship(back_populates="incidents")
    user:            Mapped["User"]                = relationship(back_populates="incidents")
    report:          Mapped["Report | None"]       = relationship(back_populates="incident", cascade="all, delete-orphan")
    
    # cascade="all, delete-orphan" ensures if an incident is deleted, its logs/chats are too.
    agent_logs:      Mapped[list["AgentLog"]]      = relationship(back_populates="incident", cascade="all, delete-orphan")
    chat_messages:   Mapped[list["ChatMessage"]]   = relationship(back_populates="incident", cascade="all, delete-orphan")

    @property
    def owner(self) -> str:
        return self.user.email if self.user else "Unknown"

    @property
    def sequential_id(self) -> int:
        from sqlalchemy import func
        from sqlalchemy.orm import object_session
        session = object_session(self)
        if session is None:
            return self.id
        
        # Calculate how many incidents this user has with an ID <= this one.
        # If older incidents are deleted, this naturally shifts down to 1.
        count = session.query(func.count(Incident.id)).filter(
            Incident.user_id == self.user_id,
            Incident.id <= self.id
        ).scalar()
        return count or self.id


class Report(Base):
    __tablename__ = "reports"

    id:          Mapped[int]         = mapped_column(primary_key=True)
    incident_id: Mapped[int]         = mapped_column(ForeignKey("incidents.id"), unique=True)
    summary:     Mapped[str]         = mapped_column(Text)
    content:     Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at:  Mapped[datetime]    = mapped_column(DateTime, server_default=func.now())
    embedding:   Mapped[list[float] | None] = mapped_column(Vector(768), nullable=True)

    incident:    Mapped["Incident"]  = relationship(back_populates="report")


class MemoryApproval(Base):
    """Only reviewed reports have a row. Existing reports start unapproved."""
    __tablename__ = "memory_approvals"
    report_id: Mapped[int] = mapped_column(ForeignKey("reports.id", ondelete="CASCADE"), primary_key=True)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class AgentLog(Base):
    __tablename__ = "agent_logs"

    # Tracks individual AI agent executions for our live UI and analytics.
    id:              Mapped[int]         = mapped_column(primary_key=True)
    incident_id:     Mapped[int]         = mapped_column(ForeignKey("incidents.id"))
    agent_name:      Mapped[str]         = mapped_column(String(100))
    status:          Mapped[str]         = mapped_column(String(50)) # 'pending', 'running', 'completed', 'failed'
    output:          Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    execution_time:  Mapped[float | None]= mapped_column(nullable=True)
    created_at:      Mapped[datetime]    = mapped_column(DateTime, server_default=func.now())

    incident:        Mapped["Incident"]  = relationship(back_populates="agent_logs")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    # Stores the conversational history for the Incident Chatbot
    id:          Mapped[int]         = mapped_column(primary_key=True)
    incident_id: Mapped[int]         = mapped_column(ForeignKey("incidents.id"))
    sender:      Mapped[str]         = mapped_column(String(50)) # 'user' or 'ai'
    content:     Mapped[str]         = mapped_column(Text)
    created_at:  Mapped[datetime]    = mapped_column(DateTime, server_default=func.now())

    incident:    Mapped["Incident"]  = relationship(back_populates="chat_messages")
