# src/main.py  (updated relevant parts)

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from src.db.database import engine, get_db, Base
from src.db import models
from src.schemas import IncidentCreate, IncidentOut
from src.auth.router import router as auth_router
from src.auth.deps import get_current_user, require_role
from src.pipeline.pipeline import process_log

from src.ai.graph import run_incident_workflow 
from src.ai.retrieval import index_report
from src.ai.retrieval import recall_similar
from prometheus_fastapi_instrumentator import Instrumentator


Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Incident Manager", version="0.3.0")
Instrumentator().instrument(app).expose(app)
app.include_router(auth_router)          # adds /auth/register and /auth/login


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/incidents", response_model=IncidentOut, status_code=201)
def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    processed = process_log(payload.raw_log)          # Phase 9-10 pipeline
    summary = processed.summary()
    past = recall_similar(payload.raw_log, k=3)   # raw_log is a string; summary is a dict
    # print(f"DEBUG - recalled {len(past)} past incidents: {past}") #for testing
    result = run_incident_workflow(summary, past_incidents=past)  # 🆕 Phase 13 graph
    analysis = result["analysis"]
    report = result["report"]

    incident = models.Incident(
        user_id=current_user.id,
        service=payload.service,
        raw_log=payload.raw_log,
        severity=report.get("severity", "UNKNOWN"),   # final severity from the report
        analysis={
            "pipeline": summary,
            "ai": analysis,
            "deep_dive": result.get("deep_dive"),      # None if the branch was skipped
        },
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    # 🆕 Phase 13: persist the final report into the (previously empty) reports table
    report_row = models.Report(
        incident_id=incident.id,
        summary=report.get("summary", ""),
        content=report,
    )
    db.add(report_row)
    db.commit()
    index_report(report_row.id, payload.raw_log)


    return incident


@app.get("/incidents", response_model=list[IncidentOut])
def list_incidents(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),   # 🔒 logged in
):
    # each user sees only their own incidents
    return db.query(models.Incident).filter(
        models.Incident.user_id == current_user.id
    ).all()


@app.delete("/incidents/{incident_id}", status_code=204)
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(require_role("admin")),    # 🔒 admin ONLY (RBAC)
):
    incident = db.get(models.Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    db.delete(incident)
    db.commit()
