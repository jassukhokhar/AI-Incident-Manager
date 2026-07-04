# tests/test_phase11_14_ai_logic.py
"""Revision test for the AI layer (Phases 11-14) — the parts that DON'T need the API.

Covers:
  - Phase 11/12/13/14 Pydantic schemas validate + model_dump.
  - Phase 13/14 graph COMPILES with the expected agent nodes.
  - Phase 14 supervisor GUARDRAILS (the deterministic routing that costs NO LLM call).

Deliberately avoids the one branch that would call Gemini (analysis present, no
report yet), so this whole file runs with NO API calls, NO quota. The live,
call-the-model behavior is covered separately by tests/test_phase14.py.

Run from the project root:
    python -m tests.test_phase11_14_ai_logic
"""

from src.ai.schemas import (
    IncidentAnalysis,
    DeepDiveAnalysis,
    IncidentReport,
    SupervisorDecision,
)
from src.ai.graph import incident_workflow, supervisor_node, route_from_supervisor, MAX_STEPS


def test_schemas_validate():
    a = IncidentAnalysis(
        root_cause="db timeout", severity="HIGH", confidence=0.9,
        summary="payment db slow", recommended_actions=["restart pool"],
    )
    assert a.model_dump()["severity"] == "HIGH"

    d = DeepDiveAnalysis(
        likely_related_services=["cart"], escalation_reason="cascading",
        detailed_remediation=["failover"],
    )
    assert "cart" in d.model_dump()["likely_related_services"]

    r = IncidentReport(
        title="Payment outage", summary="exec summary", severity="CRITICAL",
        root_cause="pool exhausted", recommended_actions=["scale"], confidence=0.8,
    )
    assert r.model_dump()["severity"] == "CRITICAL"

    s = SupervisorDecision(next_agent="investigator", reason="severe + uninvestigated")
    assert s.model_dump()["next_agent"] == "investigator"
    print("  [ok] schemas: all four validate + model_dump round-trip")


def test_graph_compiles_with_agent_nodes():
    nodes = set(incident_workflow.get_graph().nodes)
    for expected in {"supervisor", "triage", "investigator", "communications"}:
        assert expected in nodes, f"missing node: {expected}"
    print("  [ok] graph: compiles with supervisor + 3 specialist agents")


def test_supervisor_guardrail_triage_first():
    # Nothing done yet -> must triage first (deterministic, NO LLM call).
    out = supervisor_node({"summary": {"total_lines": 1}})
    assert out["next_agent"] == "triage"
    print("  [ok] guardrail 1: empty state -> triage")


def test_supervisor_guardrail_finish_when_report_exists():
    # A report already exists -> FINISH (deterministic, NO LLM call).
    out = supervisor_node({
        "summary": {}, "analysis": {"severity": "LOW"},
        "report": {"title": "done"},
    })
    assert out["next_agent"] == "FINISH"
    print("  [ok] guardrail 3: report present -> FINISH")


def test_supervisor_guardrail_deep_dive_done():
    # Deep-dive already produced, no report yet -> go straight to communications,
    # never re-investigate (deterministic, NO LLM call). This is the anti-runaway
    # brake added after Llama-3.3-70b ignored the prompt and looped on investigator.
    out = supervisor_node({
        "summary": {}, "analysis": {"severity": "CRITICAL"},
        "deep_dive": {"escalation_reason": "cascading"},
    })
    assert out["next_agent"] == "communications"
    print("  [ok] guardrail 4: deep-dive done -> communications (no re-investigate)")


def test_supervisor_guardrail_step_cap():
    # Over the step cap, no report yet -> forced to communications to wrap up
    # (deterministic, NO LLM call). This is the infinite-loop brake.
    out = supervisor_node({
        "summary": {}, "analysis": {"severity": "HIGH"},
        "steps": MAX_STEPS + 5,          # already past the cap
    })
    assert out["next_agent"] == "communications"
    print(f"  [ok] guardrail 2: steps > MAX_STEPS ({MAX_STEPS}) -> forced finish")


def test_router_reads_decision():
    assert route_from_supervisor({"next_agent": "investigator"}) == "investigator"
    assert route_from_supervisor({}) == "FINISH"      # safe default
    print("  [ok] router: returns the supervisor's chosen next_agent")


def main():
    print("PHASES 11-14 - AI layer (no-API logic)")
    test_schemas_validate()
    test_graph_compiles_with_agent_nodes()
    test_supervisor_guardrail_triage_first()
    test_supervisor_guardrail_finish_when_report_exists()
    test_supervisor_guardrail_deep_dive_done()
    test_supervisor_guardrail_step_cap()
    test_router_reads_decision()
    print("ALL AI-LOGIC TESTS PASSED  (no API calls used)")


if __name__ == "__main__":
    main()
