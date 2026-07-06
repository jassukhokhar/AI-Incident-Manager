# src/ai/schemas.py

from pydantic import BaseModel, Field
from typing import Literal

class SupervisorDecision(BaseModel):
    next_agent: Literal["monitoring", "severity", "fix", "recovery", "report"] = Field(
        description="Which specialist acts next."
    )
    reason: str = Field(description="A one-sentence justification for the choice.")


class LogAnalyzerOutput(BaseModel):
    stack_trace: str = Field(description="The isolated stack trace from the raw logs")
    error_codes: list[str] = Field(description="List of specific error codes found")
    timestamps: list[str] = Field(description="List of timestamps where errors occurred")
    summary: str = Field(description="A brief 1-sentence summary of the log failure")

class RootCauseOutput(BaseModel):
    primary_cause: str = Field(description="The exact technical reason the failure occurred")
    confidence_score: float = Field(description="Confidence from 0.0 to 1.0")
    related_components: list[str] = Field(description="List of microservices or DBs involved")

class MonitoringOutput(BaseModel):
    cpu_spike: bool = Field(description="Whether a CPU spike was detected")
    memory_spike: bool = Field(description="Whether a Memory spike was detected")
    correlating_events: list[str] = Field(description="Other system events happening at the same time")

class SeverityOutput(BaseModel):
    severity_level: str = Field(description="Strictly one of: CRITICAL, HIGH, MEDIUM, LOW")
    blast_radius: str = Field(description="Explanation of how many users/systems are affected")

class FixRecommendationOutput(BaseModel):
    immediate_action: str = Field(description="The very first thing the on-call engineer should do")
    code_changes: list[str] = Field(description="Suggested code or configuration changes")

class RecoveryPlannerOutput(BaseModel):
    rollback_required: bool = Field(description="Should the deployment be rolled back?")
    step_by_step_plan: list[str] = Field(description="Ordered list of steps to restore service")

class FinalReportOutput(BaseModel):
    executive_summary: str = Field(description="High level summary for management")
    root_cause: str = Field(description="Detailed root cause explanation")
    resolution_steps: list[str] = Field(description="How to fix and recover the system")
    severity: str = Field(description="The final severity level")
