# src/main.py  (updated relevant parts)

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from src.db.database import engine, get_db, Base
from src.db import models
from src.schemas import IncidentCreate, IncidentOut
from src.auth.router import router as auth_router
from src.auth.deps import get_current_user, require_role
from src.pipeline.pipeline import process_log

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Incident Manager", version="0.3.0")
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
    processed = process_log(payload.raw_log)        # 🆕 run the pipeline

    incident = models.Incident(
        user_id=current_user.id,
        service=payload.service,
        raw_log=payload.raw_log,
        analysis=processed.summary(),               # 🆕 store the summary (JSONB!)
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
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
    admin: models.User = Depends(require_role("admin")),     # 🔒 admin ONLY (RBAC)
):
    incident = db.get(models.Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    db.delete(incident)
    db.commit()
