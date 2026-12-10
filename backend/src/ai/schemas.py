# src/ai/schemas.py

from pydantic import BaseModel, Field, field_validator
from typing import Literal


class GroundedOutput(BaseModel):
    evidence_lines: list[int] = Field(description="Original current-incident line numbers supporting the material claims. Use [] when evidence is insufficient.")


class EvidenceVerdict(BaseModel):
    supported: bool = Field(description="All material claims follow from the cited observations and recommendations are proportionate.")


class LogAnalyzerOutput(GroundedOutput):
    stack_trace: str = Field(description="The isolated stack trace from the raw logs")
    error_codes: list[str] = Field(description="List of specific error codes found")
    timestamps: list[str] = Field(description="List of timestamps where errors occurred")
    summary: str = Field(description="A brief 1-sentence summary of the log failure")

class RootCauseOutput(GroundedOutput):
    primary_cause: str = Field(description="The exact technical reason the failure occurred")
    confidence_score: float = Field(description="Confidence from 0 to 1 given current evidence")
    related_components: list[str] = Field(description="List of microservices or DBs involved")

    @field_validator("confidence_score")
    @classmethod
    def within_unit_interval(cls, value):
        if not 0 <= value <= 1:
            raise ValueError("Confidence must be between zero and one")
        return value


class MonitoringOutput(GroundedOutput):
    cpu_spike: bool | None = Field(description="Whether CPU spiked. Null when not measured.")
    memory_spike: bool | None = Field(description="Whether memory spiked. Null when not measured.")
    correlating_events: list[str] = Field(description="Other system events happening at the same time")

class SeverityOutput(GroundedOutput):
    severity_level: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]
    blast_radius: str = Field(description="Observed impact on the cited job, requests, service or users. Include counts only when recorded.")

class FixRecommendationOutput(GroundedOutput):
    immediate_action: str = Field(description="The very first thing the on-call engineer should do")
    code_changes: list[str] = Field(description="Suggested code or configuration changes")

class RecoveryPlannerOutput(GroundedOutput):
    rollback_required: bool | None = Field(description="Whether a rollback is justified. Null when evidence is insufficient.")
    step_by_step_plan: list[str] = Field(description="Ordered list of steps to restore service")

class FinalReportOutput(GroundedOutput):
    executive_summary: str = Field(description="High level summary for management")
    root_cause: str = Field(description="Detailed root cause explanation")
    resolution_steps: list[str] = Field(description="How to fix and recover the system")
    severity: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]
    service_name: str = Field(description="The name of the service or component that generated the incident (e.g. 'AuthService', 'PaymentAPI', 'Database'). Detect this from the logs.")
