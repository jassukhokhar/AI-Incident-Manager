# src/ai/analyzer.py
"""Analyze a processed-log summary with LangChain and return structured JSON."""

import json

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from src.ai.client import llm
from src.ai.prompts import INCIDENT_ANALYSIS_SYSTEM
from src.ai.schemas import IncidentAnalysis


def analyze_incident(summary: dict) -> dict:
    """Send a log summary to Gemini using LangChain and return a structured dict."""

    # 1. Define the Prompt Template
    # NOTE: the system prompt contains a literal JSON example with { } braces.
    # We pass it as a SystemMessage (a literal message object) so LangChain does
    # NOT treat those braces as template variables. Only the "human" string tuple
    # is templated, so {log_data} is the one real variable.
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=INCIDENT_ANALYSIS_SYSTEM),
        ("human", "Analyze this incident. Structured log data:\n\n{log_data}"),
    ])

    # 2. Bind the Pydantic schema to the LLM to force JSON output
    structured_llm = llm.with_structured_output(IncidentAnalysis)

    # 3. Create the Chain using LCEL (LangChain Expression Language)
    chain = prompt | structured_llm

    try:
        # 4. Execute the chain
        # We pass 'log_data' which matches the {log_data} variable in our prompt
        result = chain.invoke({"log_data": json.dumps(summary, indent=2)})

        # result is a Pydantic object, we convert it to a dict for the database
        return result.model_dump()

    except Exception as exc:
        print(f"DEBUG - LangChain Analysis Failed: {type(exc).__name__} - {str(exc)}")
        return {
            "root_cause": "Analysis unavailable (AI service error)",
            "severity": "UNKNOWN",
            "confidence": 0.0,
            "summary": f"AI analysis failed: {type(exc).__name__}",
            "recommended_actions": [],
        }
