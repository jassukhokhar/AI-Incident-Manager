# src/ai/agents.py
import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage

# Import the specialized models from our heterogeneous client setup!
from src.ai.client import groq_llama_8b, groq_llama_70b
from src.ai import schemas
from src.ai import prompts

def log_analyzer_agent(state: dict) -> dict:
    """Extracts raw data from the log."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.LOG_ANALYZER_PROMPT),
        ("human", "Raw Log: {raw_log}")
    ])
    chain = prompt | groq_llama_8b.with_structured_output(schemas.LogAnalyzerOutput)
    
    result = chain.invoke({"raw_log": state["raw_log"]})
    return {"log_analysis": result.model_dump() if result else {}}

from src.ai.retrieval import recall_similar

def root_cause_agent(state: dict) -> dict:
    """Determines the root cause using log analysis and past incidents."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.ROOT_CAUSE_PROMPT),
        ("human", "Log Analysis: {analysis}\n\nPast Similar Incidents: {past}")
    ])
    chain = prompt | groq_llama_70b.with_structured_output(schemas.RootCauseOutput)

    try:
        # We retrieve the past incidents using the clean log analyzer summary instead of noisy raw logs!
        log_summary = state.get("log_analysis", {}).get("summary", "")
        try:
            past_incidents = recall_similar(log_summary) if log_summary else []
        except Exception as rag_err:
            print(f"RAG recall skipped in root_cause_agent: {rag_err}")
            past_incidents = []

        result = chain.invoke({
            "analysis": json.dumps(state["log_analysis"], indent=2), 
            "past": json.dumps(past_incidents, indent=2)
        })
        return {
            "root_cause": result.model_dump() if result else {},
            "past_incidents": past_incidents
        }
    except Exception as e:
        print(f"Error in root_cause_agent: {e}")
        return {
            "root_cause": {
                "primary_cause": "Unknown due to AI processing error.",
                "confidence_score": 0.0,
                "related_components": []
            },
            "past_incidents": []
        }

def monitoring_agent(state: dict) -> dict:
    """Checks for CPU/Memory spikes."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.MONITORING_PROMPT),
        ("human", "Log Analysis: {analysis}")
    ])
    chain = prompt | groq_llama_8b.with_structured_output(schemas.MonitoringOutput)
    
    try:
        result = chain.invoke({"analysis": json.dumps(state["log_analysis"], indent=2)})
        return {"monitoring": result.model_dump() if result else {}}
    except Exception as e:
        print(f"Error in monitoring_agent: {e}")
        return {"monitoring": {"cpu_spike": False, "memory_spike": False, "correlating_events": []}}

def severity_agent(state: dict) -> dict:
    """Assesses the blast radius and assigns HIGH/LOW severity."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.SEVERITY_PROMPT),
        ("human", "Root Cause: {root_cause}\nMonitoring Data: {monitoring}")
    ])
    chain = prompt | groq_llama_8b.with_structured_output(schemas.SeverityOutput)
    
    try:
        result = chain.invoke({
            "root_cause": json.dumps(state.get("root_cause", {}), indent=2),
            "monitoring": json.dumps(state.get("monitoring", {}), indent=2)
        })
        return {"severity": result.model_dump() if result else {}}
    except Exception as e:
        print(f"Error in severity_agent: {e}")
        return {"severity": {"severity_level": "UNKNOWN", "blast_radius": "Could not assess due to error"}}

def fix_agent(state: dict) -> dict:
    """Recommends actionable fixes."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.FIX_RECOMMENDATION_PROMPT),
        ("human", "Root Cause Data: {root_cause}")
    ])
    chain = prompt | groq_llama_70b.with_structured_output(schemas.FixRecommendationOutput)
    
    try:
        result = chain.invoke({"root_cause": json.dumps(state.get("root_cause", {}), indent=2)})
        return {"fixes": result.model_dump() if result else {}}
    except Exception as e:
        print(f"Error in fix_agent: {e}")
        return {"fixes": {"immediate_action": "Check logs manually.", "code_changes": []}}

def recovery_agent(state: dict) -> dict:
    """Determines if a rollback is needed."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.RECOVERY_PLANNER_PROMPT),
        ("human", "Root Cause: {root_cause}\nRecommended Fixes: {fix}")
    ])
    chain = prompt | groq_llama_8b.with_structured_output(schemas.RecoveryPlannerOutput)
    
    try:
        result = chain.invoke({
            "root_cause": json.dumps(state.get("root_cause", {}), indent=2),
            "fix": json.dumps(state.get("fixes", {}), indent=2)
        })
        return {"recovery": result.model_dump() if result else {}}
    except Exception as e:
        print(f"Error in recovery_agent: {e}")
        return {"recovery": {"rollback_required": False, "step_by_step_plan": ["Investigate manually"]}}

def report_agent(state: dict) -> dict:
    """Synthesizes all previous steps into a final executive report."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.REPORT_GENERATOR_PROMPT),
        ("human", """
        Log Data: {log}
        Root Cause: {rc}
        Monitoring: {mon}
        Severity: {sev}
        Fixes: {fix}
        Recovery: {rec}
        """)
    ])
    chain = prompt | groq_llama_70b.with_structured_output(schemas.FinalReportOutput)
    
    try:
        result = chain.invoke({
            "log": json.dumps(state.get("log_analysis", {}), indent=2),
            "rc": json.dumps(state.get("root_cause", {}), indent=2),
            "mon": json.dumps(state.get("monitoring", {}), indent=2),
            "sev": json.dumps(state.get("severity", {}), indent=2),
            "fix": json.dumps(state.get("fixes", {}), indent=2),
            "rec": json.dumps(state.get("recovery", {}), indent=2)
        })
        return {"final_report": result.model_dump() if result else {}}
    except Exception as e:
        print(f"Error in report_agent: {e}")
        return {"final_report": {
            "executive_summary": "Error generating report.", 
            "root_cause": "Unknown", 
            "resolution_steps": [], 
            "severity": "UNKNOWN", 
            "service_name": "Unknown"
        }}
