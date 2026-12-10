"""Sequential incident agents with checked evidence at every model handoff."""
import logging

from src.ai import prompts, schemas
from src.ai.client import groq_llama_8b, groq_llama_70b
from src.ai.evidence import DATA_POLICY, check_handoff, data_messages
from src.ai.retrieval import recall_similar

logger = logging.getLogger(__name__)
REVIEW = "Insufficient verified evidence. Operator review required."
FALLBACKS = {
    "log_analysis": {"summary": REVIEW, "stack_trace": "", "error_codes": [], "timestamps": []},
    "root_cause": {"primary_cause": REVIEW, "confidence_score": 0, "related_components": []},
    "monitoring": {"cpu_spike": None, "memory_spike": None, "correlating_events": []},
    "severity": {"severity_level": "UNKNOWN", "blast_radius": REVIEW},
    "fixes": {"immediate_action": REVIEW, "code_changes": []},
    "recovery": {"rollback_required": None, "step_by_step_plan": []},
    "final_report": {"executive_summary": REVIEW, "root_cause": REVIEW, "resolution_steps": [],
                     "severity": "UNKNOWN", "service_name": "Unknown"},
}


def review_result(stage, reason=None):
    result = {**FALLBACKS[stage], "review_required": True, "evidence_lines": []}
    if stage == "severity" and reason:
        result["review_reason"] = reason
    return {stage: result}


def investigate(state, stage, policy, schema, model, **inputs):
    lines = state["evidence"]
    if not lines:
        return review_result(stage, "No source lines were available.")
    try:
        messages = data_messages(policy + "\n" + DATA_POLICY, {"current_lines": lines, **inputs})
        candidate = model.with_structured_output(schema, method="json_schema", strict=True).invoke(messages)
        if not isinstance(candidate, schema):
            return review_result(stage, "The model returned no usable assessment.")
        if stage == "severity" and candidate.severity_level == "UNKNOWN":
            return review_result(stage, "The assessment could not establish impact from the source lines.")
        if check_handoff(groq_llama_70b, stage, candidate, lines):
            return {stage: {**candidate.model_dump(), "review_required": False}}
    except Exception as err:
        logger.warning("Review required at %s (%s)", stage, type(err).__name__)
        return review_result(stage, "The assessment could not be completed due to a processing error.")
    return review_result(stage, "The severity or its citations could not be verified.")


def log_analyzer_agent(state):
    return investigate(state, "log_analysis", prompts.LOG_ANALYZER_PROMPT,
                       schemas.LogAnalyzerOutput, groq_llama_8b, statistics=state.get("log_statistics", {}))


def root_cause_agent(state):
    history = []
    analysis = state["log_analysis"]
    if analysis["review_required"]:
        return {**review_result("root_cause"), "past_incidents": []}
    try:
        history = recall_similar(analysis["summary"], owner_id=state["owner_id"])
    except Exception as err:
        logger.warning("Historical recall unavailable (%s)", type(err).__name__)
    output = investigate(state, "root_cause", prompts.ROOT_CAUSE_PROMPT, schemas.RootCauseOutput,
                         groq_llama_70b, log_analysis=analysis, historical_context=history)
    return {**output, "past_incidents": [{"id": row["id"]} for row in history]}


def monitoring_agent(state):
    return investigate(state, "monitoring", prompts.MONITORING_PROMPT, schemas.MonitoringOutput,
                       groq_llama_8b, analysis=state["log_analysis"])


def severity_agent(state):
    return investigate(state, "severity", prompts.SEVERITY_PROMPT, schemas.SeverityOutput,
                       groq_llama_8b)


def fix_agent(state):
    if state["root_cause"]["review_required"]:
        return review_result("fixes")
    return investigate(state, "fixes", prompts.FIX_RECOMMENDATION_PROMPT,
                       schemas.FixRecommendationOutput, groq_llama_70b, cause=state["root_cause"])


def recovery_agent(state):
    if state["fixes"]["review_required"]:
        return review_result("recovery")
    return investigate(state, "recovery", prompts.RECOVERY_PLANNER_PROMPT, schemas.RecoveryPlannerOutput,
                       groq_llama_8b, cause=state["root_cause"], fixes=state["fixes"])


def report_agent(state):
    stages = {key: state[key] for key in FALLBACKS if key != "final_report"}
    # Preserve accepted findings even when another stage cannot establish impact or recovery.
    partial = review_result("final_report")
    reviewed = partial["final_report"]
    for stage, source, dest in (("log_analysis", "summary", "executive_summary"),
                                ("root_cause", "primary_cause", "root_cause"),
                                ("severity", "severity_level", "severity")):
        if not stages[stage]["review_required"]:
            reviewed[dest] = stages[stage][source]
            reviewed["evidence_lines"] = sorted(set(reviewed["evidence_lines"] + stages[stage]["evidence_lines"]))
    if any(value["review_required"] for value in stages.values()):
        return partial
    report = investigate(state, "final_report", prompts.REPORT_GENERATOR_PROMPT,
                         schemas.FinalReportOutput, groq_llama_70b, stages=stages)
    if report["final_report"]["review_required"] or report["final_report"]["severity"] != state["severity"]["severity_level"]:
        return partial
    return report
