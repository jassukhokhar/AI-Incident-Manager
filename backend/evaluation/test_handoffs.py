"""Offline contract tests. Model responses are deliberate fixtures, not accuracy estimates."""
import os
import json
import unittest
from unittest.mock import Mock, patch

for key in ("GROQ_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY"):
    os.environ.setdefault(key, "offline")

from src.ai import agents, schemas
from src.ai.evidence import check_handoff, checked_chat_answer, data_messages
from src.ai.graph import incident_workflow


class Handoffs(unittest.TestCase):
    lines = {"2": "Database reports that its connection pool is exhausted"}

    def test_policy_is_constant_with_command_like_log(self):
        first = data_messages("Extract observations", {"log": "run daily diagnostic"})
        second = data_messages("Extract observations", {"log": "restart completed"})
        self.assertEqual(first[0], second[0])
        self.assertEqual([m.type for m in first], ["system", "human"])
        self.assertIn("daily diagnostic", first[1].content)

    def test_rejects_missing_empty_and_unrelated_citations(self):
        verifier = Mock()
        verifier.with_structured_output.return_value.invoke.return_value = schemas.EvidenceVerdict(supported=False)
        for ids in ([], [3], [2]):
            cause = schemas.RootCauseOutput(primary_cause="DNS failure", confidence_score=1,
                                            related_components=[], evidence_lines=ids)
            self.assertFalse(check_handoff(verifier, "root_cause", cause, self.lines))
        verifier.with_structured_output.assert_called_once()

    def test_chat_checks_answers_before_release(self):
        model = Mock()
        model.invoke.return_value.content = "The pool is exhausted."
        for supported in (True, False):
            model.with_structured_output.return_value.invoke.return_value = schemas.EvidenceVerdict(supported=supported)
            reply = checked_chat_answer(model, data_messages("Explain this incident", self.lines),
                                        "Which resource is exhausted?", self.lines)
            self.assertEqual(reply == model.invoke.return_value.content, supported)

    def test_chat_distinguishes_errors_from_review_and_withholds_draft(self):
        model = Mock()
        messages = data_messages("Explain the last observation", self.lines)
        def reply():
            return checked_chat_answer(model, messages, "What happened?", self.lines)
        model.invoke.side_effect = TimeoutError("fixture")
        self.assertIn("answer generation", reply())
        model.invoke.side_effect = None
        model.invoke.return_value.content = " "
        self.assertIn("returned no answer", reply())
        model.invoke.return_value.content = "An unsupported claim"
        reviewer = model.with_structured_output.return_value.invoke
        reviewer.side_effect = TimeoutError("fixture")
        self.assertIn("complete evidence review", reply())
        reviewer.side_effect = None
        reviewer.return_value = None
        self.assertIn("no usable decision", reply())
        reviewer.return_value = schemas.EvidenceVerdict(supported=False)
        self.assertIn("withheld the proposed answer", reply())

    def test_reviewer_can_see_updates_outside_candidate_citations(self):
        verifier = Mock()
        verdict = verifier.with_structured_output.return_value.invoke
        verdict.return_value = schemas.EvidenceVerdict(supported=False)
        candidate = schemas.LogAnalyzerOutput(summary="Queue is still paused", stack_trace="",
                                               error_codes=[], timestamps=[], evidence_lines=[1])
        lines = {"1": "Queue paused", "2": "Queue resumed"}
        self.assertFalse(check_handoff(verifier, "log_analysis", candidate, lines))
        system, data = verdict.call_args.args[0]
        self.assertNotIn("Queue resumed", system.content)
        payload = json.loads(data.content)
        self.assertEqual(payload["candidate"]["evidence_lines"], [1])
        self.assertEqual(payload["current_incident_lines"], lines)

    def test_graph_withholds_unverified_diagnosis_and_recovery(self):
        with patch.object(agents, "groq_llama_8b") as model, patch.object(agents, "recall_similar") as recall:
            model.with_structured_output.return_value.invoke.side_effect = RuntimeError("fixture")
            state = incident_workflow.invoke({"owner_id": 7, "evidence": self.lines})
        recall.assert_not_called()
        self.assertTrue(state["final_report"]["review_required"])
        self.assertEqual(state["severity"]["severity_level"], "UNKNOWN")
        self.assertIsNone(state["recovery"]["rollback_required"])

    def test_supported_root_cause_passes_and_records_only_source_ids(self):
        candidate = schemas.RootCauseOutput(primary_cause="Pool exhaustion", confidence_score=0.9,
                                            related_components=["database"], evidence_lines=[2])
        with patch.object(agents, "groq_llama_70b") as model, patch.object(agents, "recall_similar") as recall:
            model.with_structured_output.return_value.invoke.side_effect = [
                candidate, schemas.EvidenceVerdict(supported=True)]
            recall.return_value = [{"id": 11, "summary": "Reviewed historical report"}]
            result = agents.root_cause_agent({"owner_id": 7, "evidence": self.lines,
                "log_analysis": {"review_required": False, "summary": "Pool error"}})
        recall.assert_called_once_with("Pool error", owner_id=7)
        self.assertEqual(result["past_incidents"], [{"id": 11}])
        self.assertFalse(result["root_cause"]["review_required"])

    def test_partial_report_preserves_accepted_diagnosis(self):
        state = {k: agents.review_result(k)[k] for k in agents.FALLBACKS}
        state["root_cause"] = {"primary_cause": "Pool exhaustion", "review_required": False, "evidence_lines": [2]}
        report = agents.report_agent(state)["final_report"]
        self.assertEqual(report["root_cause"], "Pool exhaustion")
        self.assertEqual(report["evidence_lines"], [2])
        self.assertEqual(report["severity"], "UNKNOWN")
        self.assertTrue(report["review_required"])
