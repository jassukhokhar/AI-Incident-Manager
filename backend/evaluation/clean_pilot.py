"""One synthetic clean case, through all graph stages, with empty historical memory."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

from dotenv import dotenv_values
import os

# Read only the application's Groq key. The pilot never opens the incident database.
config = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
os.environ.setdefault("GROQ_API_KEY", config.get("GROQ_API_KEY") or "")
os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"] = "unused"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["LANGSMITH_TRACING"] = os.environ["LANGCHAIN_TRACING_V2"] = "false"
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[1]))

from src.ai.graph import IncidentState, incident_workflow
from src.pipeline.pipeline import process_log

raw = "2026-01-01 12:00:00 ERROR [checkout] Database connection pool exhausted: all 10 connections are busy."
processed = process_log(raw)
if "evidence" in IncidentState.__annotations__:
    initial = {"evidence": {str(e.line_no): e.raw for e in processed.entries}, "owner_id": 1, "log_statistics": processed.summary()}
else:
    initial = {"raw_log": json.dumps({"summary": processed.summary(),
                                      "error_lines": [e.raw for e in processed.entries if e.is_error]})}
with patch("src.ai.agents.recall_similar", return_value=[]):
    state = incident_workflow.invoke(initial)
report = state["final_report"]
print(json.dumps({"root_cause": state["root_cause"], "final_report": report}, indent=2))
