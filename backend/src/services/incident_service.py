# src/services/incident_service.py
import json
import time
from sqlalchemy.orm import Session
from src.db import models
from src.db.database import SessionLocal
from src.schemas import IncidentCreate

from src.ai.graph import incident_workflow
from src.ai.retrieval import index_report
from src.pipeline.pipeline import process_log

class IncidentService:
    @staticmethod
    def create_incident_async(db: Session, user_id: int, payload: IncidentCreate) -> models.Incident:
        """
        Creates the incident immediately and returns it so the UI can load.
        The AI pipeline will be triggered in the background.
        """
        # Create a blank incident first
        incident = models.Incident(
            user_id=user_id,
            service=payload.service,
            raw_log=payload.raw_log,
            status="analyzing", # New status
            severity="PENDING",
        )
        db.add(incident)
        db.commit()
        db.refresh(incident)

        return incident

    @staticmethod
    def process_incident_background(incident_id: int, raw_log: str):
        """
        This runs in a FastAPI BackgroundTask. It streams the LangGraph execution
        and writes progress to the AgentLog table so the frontend can watch.

        IMPORTANT: this opens and owns its OWN database session. The request that
        scheduled this task has already returned (HTTP 202), so its request-scoped
        session is closed. Reusing it would raise "session is closed" / detached
        errors intermittently. We open a fresh session and always close it.
        """
        print(f"[pipeline] Starting background AI pipeline for incident {incident_id}")

        # 0. Legacy Pipeline Pre-Processing!
        try:
            processed_log = process_log(raw_log)
            structured_payload = {
                "summary": processed_log.summary(),
                "error_lines": [e.raw for e in processed_log.entries if e.is_error]
            }
            ai_input_log = json.dumps(structured_payload, indent=2)
            print("[pipeline] Successfully pre-processed log with legacy pipeline")
        except Exception as e:
            print(f"[pipeline] Legacy pipeline failed, falling back to raw log. Error: {e}")
            ai_input_log = raw_log

        db = SessionLocal()
        try:
            start_time = time.time()
            # Accumulate the entire state to pass to the frontend
            full_state = {}

            # 2. Stream the LangGraph execution!
            for event in incident_workflow.stream({"raw_log": ai_input_log}):
                for agent_name, agent_output in event.items():
                    print(f"[pipeline] Agent {agent_name} completed.")

                    # Update our accumulated state
                    if isinstance(agent_output, dict):
                        full_state.update(agent_output)

                    # Write to the AgentLog table for the Live UI!
                    log_entry = models.AgentLog(
                        incident_id=incident_id,
                        agent_name=agent_name,
                        status="completed",
                        output=agent_output,
                        execution_time=round(time.time() - start_time, 2)
                    )
                    db.add(log_entry)
                    db.commit()

                    start_time = time.time() # Reset timer for the next agent

                    # If the final report is generated, save it to the Reports table
                    if agent_name == "report" and "final_report" in agent_output:
                        report_data = agent_output["final_report"]

                        # Update the main incident row
                        incident = db.query(models.Incident).filter(models.Incident.id == incident_id).first()
                        incident.status = "resolved"
                        incident.severity = report_data.get("severity", "UNKNOWN")
                        incident.service = report_data.get("service_name", incident.service)
                        # SAVE THE FULL STATE (Root Cause, Monitoring, Fixes, Recovery, Report)
                        incident.analysis = full_state

                        # Save the report
                        report_row = models.Report(
                            incident_id=incident_id,
                            summary=report_data.get("executive_summary", ""),
                            content=full_state,
                        )
                        db.add(report_row)
                        db.commit()

                        # Index for future RAG (embed clean summary instead of noisy raw logs).
                        # Non-fatal: a bad embedding call must not mark a successful run as failed.
                        try:
                            index_report(report_row.id, report_row.summary)
                        except Exception as embed_err:
                            print(f"[pipeline] RAG indexing skipped for report {report_row.id}: {embed_err}")
        except Exception as e:
            # Never let a background failure leave the incident stuck on "analyzing".
            db.rollback()
            print(f"[pipeline] Background pipeline FAILED for incident {incident_id}: {e}")
            incident = db.query(models.Incident).filter(models.Incident.id == incident_id).first()
            if incident is not None:
                incident.status = "failed"
                db.commit()
        finally:
            db.close()
