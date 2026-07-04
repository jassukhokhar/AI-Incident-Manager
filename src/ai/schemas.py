# src/ai/schemas.py
"""Pydantic schemas used specifically for AI Structured Outputs."""

from pydantic import BaseModel, Field


class IncidentAnalysis(BaseModel):
    """The exact JSON structure we expect the LLM to return."""

    root_cause: str = Field(description="A 1-sentence explanation of the root cause.")
    severity: str = Field(description="Must be LOW, MEDIUM, HIGH, or CRITICAL.")
    confidence: float = Field(description="A score from 0.0 to 1.0 indicating confidence.")
    summary: str = Field(description="A detailed summary of what happened.")
    recommended_actions: list[str] = Field(description="List of steps to fix the issue.")


class DeepDiveAnalysis(BaseModel):
    """Phase 13: second-pass investigation, only run for HIGH/CRITICAL incidents."""

    likely_related_services: list[str] = Field(
        description="Other services that may be impacted or involved, based only on the data."
    )
    escalation_reason: str = Field(description="Why this incident needed a deeper investigation.")
    detailed_remediation: list[str] = Field(
        description="Specific, ordered remediation steps a human on-call engineer should take."
    )


class IncidentReport(BaseModel):
    """Phase 13: final structured report, merging analysis (+ deep_dive if any)."""

    title: str = Field(description="A short, human-readable incident title.")
    summary: str = Field(description="An executive summary suitable for a status page or Slack update.")
    severity: str = Field(description="Final severity: LOW, MEDIUM, HIGH, or CRITICAL.")
    root_cause: str = Field(description="The root cause, refined using all available analysis.")
    recommended_actions: list[str] = Field(description="Final, prioritized list of actions.")
    confidence: float = Field(description="Overall confidence from 0.0 to 1.0.")

class SupervisorDecision(BaseModel):
    """Phase 14: the supervisor's routing choice — i.e. one hand-off."""

    next_agent: str = Field(
        description="Which specialist acts next: 'investigator' or 'communications'."
    )
    reason: str = Field(description="A one-sentence justification for the choice.")
