# src/ai/graph.py
"""Phase 14: a SUPERVISOR-led multi-agent workflow.

    START -> supervisor --decides--> triage | investigator | communications
                ^                              |
                └──────────────────────────────┘  (every agent reports BACK)
             ...until the supervisor says FINISH -> END

The supervisor is an LLM "manager": it reads the state and picks the next agent.
Deterministic guardrails wrap that choice so the team ALWAYS triages first,
ALWAYS ends with a report, and can NEVER loop forever (a hard step cap)."""

import json
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from src.ai.client import llm
from src.ai.agents import triage_agent, investigator_agent, communications_agent
from src.ai.prompts import SUPERVISOR_SYSTEM
from src.ai.schemas import SupervisorDecision


# 1. THE STATE — shared clipboard. Same 4 result keys as Phase 13, plus 3 keys
#    the supervisor uses to coordinate the team.
class IncidentState(TypedDict, total=False):
    summary: dict           # INPUT: processed-log summary
    analysis: dict          # set by triage
    deep_dive: dict         # set by investigator (severe incidents only)
    report: dict            # set by communications — the final output
    next_agent: str         # the supervisor's latest hand-off
    steps: int              # loop counter (feeds the safety cap)
    supervisor_log: list    # human-readable trail of the manager's decisions
    past_incidents: list[str]        # RAG context: similar past incidents

# 2. THE SUPERVISOR CHAIN — used ONLY for the one genuine judgment call.
_supervisor_chain = (
    ChatPromptTemplate.from_messages([
        SystemMessage(content=SUPERVISOR_SYSTEM),
        ("human",
         "First-pass analysis:\n\n{analysis}\n\n"
         "Deep-dive so far (may be empty):\n\n{deep_dive}\n\n"
         "Choose the next agent."),
    ])
    | llm.with_structured_output(SupervisorDecision)
)

MAX_STEPS = 6            # hard cap: supervisor can be visited at most this many times
_SEVERE = {"HIGH", "CRITICAL"}


# 3. THE SUPERVISOR NODE — deterministic guardrails + ONE LLM judgment call.
def supervisor_node(state: IncidentState) -> dict:
    steps = state.get("steps", 0) + 1
    log = state.get("supervisor_log", [])

    # Guardrail 1: nothing done yet -> must triage first. (no LLM call)
    if "analysis" not in state:
        return {"next_agent": "triage", "steps": steps,
                "supervisor_log": log + ["start -> triage"]}

    # Guardrail 2: safety cap -> force a clean finish. (no LLM call)
    if steps > MAX_STEPS:
        nxt = "communications" if "report" not in state else "FINISH"
        return {"next_agent": nxt, "steps": steps,
                "supervisor_log": log + [f"cap reached -> {nxt}"]}

    # Guardrail 3: report already written -> we're done. (no LLM call)
    if "report" in state:
        return {"next_agent": "FINISH", "steps": steps,
                "supervisor_log": log + ["report ready -> FINISH"]}
    
     # Guardrail 4: the investigator already produced a deep-dive -> do NOT
    # re-investigate. Some models (e.g. Llama-3.3-70b) ignore the prompt's
    # "don't investigate twice" rule and loop; enforce it deterministically.
    if "deep_dive" in state:
        return {"next_agent": "communications", "steps": steps,
                "supervisor_log": log + ["deep-dive done -> communications"]}

    # JUDGMENT CALL: triage done, no report yet. Let the LLM manager decide.
    try:
        decision = _supervisor_chain.invoke({
            "analysis": json.dumps(state["analysis"], indent=2),
            "deep_dive": json.dumps(state.get("deep_dive", {}), indent=2),
        })
        nxt = decision.next_agent.strip().lower()
        if nxt not in {"investigator", "communications"}:
            nxt = "communications"                 # validate the hand-off
        reason = decision.reason
    except Exception as exc:
        print(f"DEBUG - supervisor failed: {type(exc).__name__} - {exc}")
        # Fallback: reproduce the Phase 13 rule so we still behave sensibly.
        severity = state["analysis"].get("severity", "UNKNOWN").upper()
        nxt = ("investigator"
               if severity in _SEVERE and "deep_dive" not in state
               else "communications")
        reason = f"supervisor fallback ({type(exc).__name__})"

    return {"next_agent": nxt, "steps": steps,
            "supervisor_log": log + [f"decided -> {nxt} ({reason})"]}


# 4. THE ROUTER — reads the supervisor's decision, returns the next node's name.
def route_from_supervisor(state: IncidentState) -> str:
    return state.get("next_agent", "FINISH")


# 5. BUILD & COMPILE THE GRAPH
def _build_graph():
    graph = StateGraph(IncidentState)

    graph.add_node("supervisor", supervisor_node)
    graph.add_node("triage", triage_agent)
    graph.add_node("investigator", investigator_agent)
    graph.add_node("communications", communications_agent)

    graph.add_edge(START, "supervisor")            # the manager runs first
    graph.add_conditional_edges(                   # the hand-off
        "supervisor",
        route_from_supervisor,
        {
            "triage": "triage",
            "investigator": "investigator",
            "communications": "communications",
            "FINISH": END,
        },
    )
    # every specialist reports BACK to the supervisor — this is what makes the loop
    graph.add_edge("triage", "supervisor")
    graph.add_edge("investigator", "supervisor")
    graph.add_edge("communications", "supervisor")

    return graph.compile()


# One compiled workflow, shared for the whole app.
incident_workflow = _build_graph()


def run_incident_workflow(summary: dict, past_incidents: list[str] | None = None) -> dict:
    """Public entry point: run the whole team and return the final state dict.
    Guaranteed to contain 'analysis' and 'report' (the guardrails ensure it)."""
    return incident_workflow.invoke({
        "summary": summary,
        "past_incidents": past_incidents or [],
    })

