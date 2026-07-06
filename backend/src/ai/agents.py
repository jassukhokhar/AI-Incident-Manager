# src/ai/agents.py
import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage

# We import the single Groq LLM instance from your existing client setup!
from src.ai.client import llm
from src.ai import schemas
from src.ai import prompts

def log_analyzer_agent(state: dict) -> dict:
    """Extracts raw data from the log."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.LOG_ANALYZER_PROMPT),
        ("human", "Raw Log: {raw_log}")
    ])
    chain = prompt | llm.with_structured_output(schemas.LogAnalyzerOutput)
    
    result = chain.invoke({"raw_log": state["raw_log"]})
    return {"log_analysis": result.model_dump()}

def root_cause_agent(state: dict) -> dict:
    """Determines the root cause using log analysis and past incidents."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.ROOT_CAUSE_PROMPT),
        ("human", "Log Analysis: {analysis}\n\nPast Similar Incidents: {past}")
    ])
    chain = prompt | llm.with_structured_output(schemas.RootCauseOutput)
    
    result = chain.invoke({
        "analysis": json.dumps(state["log_analysis"], indent=2), 
        "past": json.dumps(state.get("past_incidents", []), indent=2)
    })
    return {"root_cause": result.model_dump()}

def monitoring_agent(state: dict) -> dict:
    """Checks for CPU/Memory spikes."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.MONITORING_PROMPT),
        ("human", "Log Analysis: {analysis}")
    ])
    chain = prompt | llm.with_structured_output(schemas.MonitoringOutput)
    
    result = chain.invoke({"analysis": json.dumps(state["log_analysis"], indent=2)})
    return {"monitoring": result.model_dump()}

def severity_agent(state: dict) -> dict:
    """Assesses the blast radius and assigns HIGH/LOW severity."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.SEVERITY_PROMPT),
        ("human", "Root Cause: {root_cause}\nMonitoring Data: {monitoring}")
    ])
    chain = prompt | llm.with_structured_output(schemas.SeverityOutput)
    
    result = chain.invoke({
        "root_cause": json.dumps(state["root_cause"], indent=2),
        "monitoring": json.dumps(state["monitoring"], indent=2)
    })
    return {"severity": result.model_dump()}

def fix_agent(state: dict) -> dict:
    """Recommends actionable fixes."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.FIX_RECOMMENDATION_PROMPT),
        ("human", "Root Cause Data: {root_cause}")
    ])
    chain = prompt | llm.with_structured_output(schemas.FixRecommendationOutput)
    
    result = chain.invoke({"root_cause": json.dumps(state["root_cause"], indent=2)})
    return {"fixes": result.model_dump()}

def recovery_agent(state: dict) -> dict:
    """Determines if a rollback is needed."""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=prompts.RECOVERY_PLANNER_PROMPT),
        ("human", "Root Cause: {root_cause}\nRecommended Fixes: {fix}")
    ])
    chain = prompt | llm.with_structured_output(schemas.RecoveryPlannerOutput)
    
    result = chain.invoke({
        "root_cause": json.dumps(state["root_cause"], indent=2),
        "fix": json.dumps(state["fixes"], indent=2)
    })
    return {"recovery": result.model_dump()}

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
    chain = prompt | llm.with_structured_output(schemas.FinalReportOutput)
    
    result = chain.invoke({
        "log": json.dumps(state.get("log_analysis", {}), indent=2),
        "rc": json.dumps(state.get("root_cause", {}), indent=2),
        "mon": json.dumps(state.get("monitoring", {}), indent=2),
        "sev": json.dumps(state.get("severity", {}), indent=2),
        "fix": json.dumps(state.get("fixes", {}), indent=2),
        "rec": json.dumps(state.get("recovery", {}), indent=2)
    })
    return {"final_report": result.model_dump()}
