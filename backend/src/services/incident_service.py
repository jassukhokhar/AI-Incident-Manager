# src/services/incident_service.py
import json
import time
from sqlalchemy.orm import Session
from src.db import models
from src.schemas import IncidentCreate

from src.ai.graph import incident_workflow 
from src.ai.retrieval import index_report, recall_similar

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
    def process_incident_background(db: Session, incident_id: int, raw_log: str):
        """
        This runs in a FastAPI BackgroundTask. It streams the LangGraph execution
        and writes progress to the AgentLog table so the frontend can watch.
        """
        print(f"🚀 Starting background AI pipeline for incident {incident_id}")
        
        # 1. Get past similar incidents (RAG)
        past = recall_similar(raw_log, k=3)
        
        start_time = time.time()
        
        # 2. Stream the LangGraph execution!
        # .stream() yields an event every time a node finishes.
        for event in incident_workflow.stream({"raw_log": raw_log, "past_incidents": past}):
            # 'event' is a dict like {'log_analyzer': {'log_analysis': {...}}}
            for agent_name, agent_output in event.items():
                print(f"✅ Agent {agent_name} completed.")
                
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
                    incident.analysis = report_data
                    
                    # Save the report
                    report_row = models.Report(
                        incident_id=incident_id,
                        summary=report_data.get("executive_summary", ""),
                        content=report_data,
                    )
                    db.add(report_row)
                    db.commit()
                    
                    # Index for future RAG
                    index_report(report_row.id, raw_log)
