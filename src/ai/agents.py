# src/ai/agents.py
"""Phase 14: the specialist agents. Each agent = a persona + ONE job.

They are LangGraph nodes (take state, return a state update), but we keep them
here — separate from the graph wiring in graph.py — so each can be read, reasoned
about, and tested on its own. This is the multi-agent 'separation of concerns'."""

import json

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from src.ai.client import llm
from src.ai.analyzer import analyze_incident          # reuse Phase 12 unchanged
from src.ai.prompts import DEEP_DIVE_SYSTEM, REPORT_SYSTEM
from src.ai.schemas import DeepDiveAnalysis, IncidentReport


# 🚑 TRIAGE AGENT — the first responder. Reuses the Phase 12 analyzer exactly.
def triage_agent(state: dict) -> dict:
    """First-pass severity + root cause."""
    summary = state["summary"]
    past = state.get("past_incidents", [])
    if past:
        # AUGMENT: attach similar past incidents so the analyzer can say
        # "we've seen this before." analyze_incident json.dumps the whole dict,
        # so they ride along into the prompt automatically.
        summary = {**summary, "similar_past_incidents": past}
    analysis = analyze_incident(summary)
    return {"analysis": analysis}



# 🕵️ INVESTIGATOR AGENT — the deep-dive detective for severe incidents.
def investigator_agent(state: dict) -> dict:
    """Deeper, more expensive pass. Only reached when the supervisor asks."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=DEEP_DIVE_SYSTEM),
        ("human",
         "Log summary:\n\n{log_data}\n\nFirst-pass analysis:\n\n{analysis}"),
    ])
    chain = prompt | llm.with_structured_output(DeepDiveAnalysis)
    try:
        result = chain.invoke({
            "log_data": json.dumps(state["summary"], indent=2),
            "analysis": json.dumps(state["analysis"], indent=2),
        })
        return {"deep_dive": result.model_dump()}
    except Exception as exc:
        print(f"DEBUG - investigator failed: {type(exc).__name__} - {exc}")
        return {"deep_dive": {"error": f"investigator failed: {type(exc).__name__}"}}


# 📢 COMMUNICATIONS AGENT — the incident commander who writes the final report.
def communications_agent(state: dict) -> dict:
    """Folds analysis (+ deep_dive if present) into one final report."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=REPORT_SYSTEM),
        ("human",
         "First-pass analysis:\n\n{analysis}\n\n"
         "Deep-dive investigation (may be empty):\n\n{deep_dive}"),
    ])
    chain = prompt | llm.with_structured_output(IncidentReport)
    try:
        result = chain.invoke({
            "analysis": json.dumps(state["analysis"], indent=2),
            "deep_dive": json.dumps(state.get("deep_dive", {}), indent=2),
        })
        return {"report": result.model_dump()}
    except Exception as exc:
        print(f"DEBUG - communications failed: {type(exc).__name__} - {exc}")
        a = state["analysis"]
        return {"report": {
            "title": "Incident report (fallback)",
            "summary": a.get("summary", "Report generation failed."),
            "severity": a.get("severity", "UNKNOWN"),
            "root_cause": a.get("root_cause", "unknown"),
            "recommended_actions": a.get("recommended_actions", []),
            "confidence": 0.0,
        }}
