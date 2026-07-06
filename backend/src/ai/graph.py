# src/ai/graph.py
import json
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from src.ai.client import llm
from src.ai.schemas import SupervisorDecision
from src.ai import prompts
from src.ai.agents import (
    log_analyzer_agent, root_cause_agent, monitoring_agent,
    severity_agent, fix_agent, recovery_agent, report_agent
)

# 1. THE STATE
class IncidentState(TypedDict, total=False):
    raw_log: str
    past_incidents: list[str]
    log_analysis: dict
    root_cause: dict
    monitoring: dict
    severity: dict
    fixes: dict
    recovery: dict
    final_report: dict
    
    next_agent: str
    steps: int
    supervisor_log: list

# 2. THE SUPERVISOR CHAIN
_supervisor_chain = (
    ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.SUPERVISOR_PROMPT),
        ("human",
         "Root Cause so far:\n\n{root_cause}\n\n"
         "Current State Keys populated: {keys}\n\n"
         "Choose the next agent."),
    ])
    | llm.with_structured_output(SupervisorDecision)
)

MAX_STEPS = 10  # Increased for 7 agents

# 3. THE SUPERVISOR NODE (With your Guardrails)
def supervisor_node(state: IncidentState) -> dict:
    steps = state.get("steps", 0) + 1
    log = state.get("supervisor_log", [])

    # Guardrail 1: Must analyze log first
    if "log_analysis" not in state:
        return {"next_agent": "log_analyzer", "steps": steps, "supervisor_log": log + ["start -> log_analyzer"]}

    # Guardrail 2: Must find root cause next
    if "root_cause" not in state:
        return {"next_agent": "root_cause", "steps": steps, "supervisor_log": log + ["log_analysis done -> root_cause"]}

    # Guardrail 3: Hard cap safety
    if steps > MAX_STEPS:
        nxt = "report" if "final_report" not in state else "FINISH"
        return {"next_agent": nxt, "steps": steps, "supervisor_log": log + [f"cap reached -> {nxt}"]}

    # Guardrail 4: Report already written
    if "final_report" in state:
        return {"next_agent": "FINISH", "steps": steps, "supervisor_log": log + ["report ready -> FINISH"]}

    # JUDGMENT CALL: Let the manager decide who goes next
    keys = list(state.keys())
    try:
        decision = _supervisor_chain.invoke({
            "root_cause": json.dumps(state.get("root_cause", {}), indent=2),
            "keys": json.dumps(keys)
        })
        nxt = decision.next_agent.strip().lower()
        if nxt not in {"monitoring", "severity", "fix", "recovery", "report"}:
            nxt = "report"
        reason = decision.reason
    except Exception as exc:
        print(f"DEBUG - supervisor failed: {type(exc).__name__} - {exc}")
        nxt = "report"
        reason = "supervisor fallback"

    return {"next_agent": nxt, "steps": steps, "supervisor_log": log + [f"decided -> {nxt} ({reason})"]}

# 4. THE ROUTER
def route_from_supervisor(state: IncidentState) -> str:
    return state.get("next_agent", "FINISH")

# 5. BUILD & COMPILE THE GRAPH
def _build_graph():
    graph = StateGraph(IncidentState)

    # Add all nodes
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("log_analyzer", log_analyzer_agent)
    graph.add_node("root_cause", root_cause_agent)
    graph.add_node("monitoring", monitoring_agent)
    graph.add_node("severity", severity_agent)
    graph.add_node("fix", fix_agent)
    graph.add_node("recovery", recovery_agent)
    graph.add_node("report", report_agent)

    # Start at the supervisor
    graph.add_edge(START, "supervisor")
    
    # Hand-offs
    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "log_analyzer": "log_analyzer",
            "root_cause": "root_cause",
            "monitoring": "monitoring",
            "severity": "severity",
            "fix": "fix",
            "recovery": "recovery",
            "report": "report",
            "FINISH": END,
        },
    )
    
    # Hub and Spoke: Every specialist reports BACK to the supervisor
    for agent in ["log_analyzer", "root_cause", "monitoring", "severity", "fix", "recovery", "report"]:
        graph.add_edge(agent, "supervisor")

    return graph.compile()

# One compiled workflow
incident_workflow = _build_graph()

def run_incident_workflow(raw_log: str, past_incidents: list[str] | None = None) -> dict:
    """Public entry point."""
    return incident_workflow.invoke({
        "raw_log": raw_log,
        "past_incidents": past_incidents or [],
    })
