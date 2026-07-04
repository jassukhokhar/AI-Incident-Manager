# tests/test_phase15_rag.py
"""Revision test for Phase 15 (RAG) — the parts that DON'T need the API.

Covers:
  - The AUGMENT step: triage_agent folds recalled past incidents into the
    summary before analysis (the "Augmented" in Retrieval-Augmented Generation).
  - triage_agent leaves the summary untouched when there is no history.
  - The Report model gained a Vector(768) embedding column (nullable).
  - run_incident_workflow accepts the past_incidents kwarg (the RAG wiring).

Deliberately avoids real embedding + LLM calls: we monkeypatch analyze_incident
to CAPTURE what triage sends it, so this whole file runs with NO API calls, NO
quota. The live embed/recall behavior is tested manually (see the phase notes,
STEP 6) because it needs real history in Postgres to retrieve from.

Run from the project root:
    python -m tests.test_phase15_rag
"""

import inspect

import src.ai.agents as agents_mod
from src.db.models import Report
from src.ai.graph import run_incident_workflow


def test_triage_augments_with_past_incidents():
    # When history is recalled, triage must inject it into the summary so the
    # analyzer can "see we've seen this before" -- this IS the augment step.
    captured = {}
    original = agents_mod.analyze_incident

    def fake_analyze(summary):
        captured["summary"] = summary
        return {"severity": "LOW", "summary": "captured"}

    agents_mod.analyze_incident = fake_analyze
    try:
        state = {
            "summary": {"error_count": 2, "services": ["payment"]},
            "past_incidents": ["Redis pool exhausted; checkout timing out"],
        }
        out = agents_mod.triage_agent(state)
    finally:
        agents_mod.analyze_incident = original     # always restore

    sent = captured["summary"]
    assert sent["similar_past_incidents"] == ["Redis pool exhausted; checkout timing out"]
    assert sent["error_count"] == 2                 # original keys preserved
    assert sent["services"] == ["payment"]
    assert out["analysis"]["severity"] == "LOW"
    print("  [ok] augment: triage folds recalled incidents into the summary")


def test_triage_untouched_without_history():
    # No past incidents -> summary passes through unchanged (no stray key).
    captured = {}
    original = agents_mod.analyze_incident

    def fake_analyze(summary):
        captured["summary"] = summary
        return {"severity": "LOW"}

    agents_mod.analyze_incident = fake_analyze
    try:
        agents_mod.triage_agent({"summary": {"error_count": 0}})
    finally:
        agents_mod.analyze_incident = original

    assert "similar_past_incidents" not in captured["summary"]
    print("  [ok] no-history: summary passes through untouched")


def test_report_has_embedding_column():
    # The Phase 15 schema change: reports gained a 768-dim vector column.
    col = Report.__table__.columns["embedding"]
    assert col.type.dim == 768, "embedding must be Vector(768) for text-embedding-004"
    assert col.nullable is True, "old reports have no vector -> must be nullable"
    print("  [ok] schema: Report.embedding is Vector(768), nullable")


def test_workflow_accepts_past_incidents():
    # The RAG wiring: the public entry point must take past_incidents.
    params = inspect.signature(run_incident_workflow).parameters
    assert "past_incidents" in params, "run_incident_workflow must accept past_incidents"
    print("  [ok] wiring: run_incident_workflow(summary, past_incidents=...)")


def main():
    print("PHASE 15 - RAG (no-API logic)")
    test_triage_augments_with_past_incidents()
    test_triage_untouched_without_history()
    test_report_has_embedding_column()
    test_workflow_accepts_past_incidents()
    print("ALL RAG-LOGIC TESTS PASSED  (no API calls used)")


if __name__ == "__main__":
    main()
