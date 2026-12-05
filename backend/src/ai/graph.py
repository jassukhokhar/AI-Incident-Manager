# src/ai/graph.py
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from src.ai.agents import (
    log_analyzer_agent, root_cause_agent, monitoring_agent,
    severity_agent, fix_agent, recovery_agent, report_agent
)

# 1. THE STATE
class IncidentState(TypedDict, total=False):
    evidence: dict[str, str]
    log_statistics: dict
    owner_id: int
    past_incidents: list[dict]
    log_analysis: dict
    root_cause: dict
    monitoring: dict
    severity: dict
    fixes: dict
    recovery: dict
    final_report: dict

# 2. BUILD & COMPILE THE GRAPH
def _build_graph():
    graph = StateGraph(IncidentState)

    # Add all nodes
    graph.add_node("log_analyzer", log_analyzer_agent)
    graph.add_node("root_cause", root_cause_agent)
    graph.add_node("monitoring", monitoring_agent)
    graph.add_node("severity", severity_agent)
    graph.add_node("fix", fix_agent)
    graph.add_node("recovery", recovery_agent)
    graph.add_node("report", report_agent)

    # Wire them strictly sequentially
    graph.add_edge(START, "log_analyzer")
    graph.add_edge("log_analyzer", "root_cause")
    graph.add_edge("root_cause", "monitoring")
    graph.add_edge("monitoring", "severity")
    graph.add_edge("severity", "fix")
    graph.add_edge("fix", "recovery")
    graph.add_edge("recovery", "report")
    graph.add_edge("report", END)

    return graph.compile()

# One compiled workflow
incident_workflow = _build_graph()
