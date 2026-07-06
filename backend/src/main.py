# src/main.py  (updated relevant parts)

import asyncio
import json

from fastapi import FastAPI, HTTPException, Depends , Request,BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from src.db.database import engine, get_db, Base
from src.db import models
from src.schemas import IncidentCreate, IncidentOut,IncidentDetailOut,IncidentStatusUpdate
from src.auth.router import router as auth_router
from src.auth.deps import get_current_user, require_role
from src.services.incident_service import IncidentService

from prometheus_fastapi_instrumentator import Instrumentator
from fastapi.middleware.cors import CORSMiddleware   

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from src.limiter import limiter



Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Incident Manager", version="0.3.0")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# 🆕 allow the React dev server (different origin) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],   # Vite's dev server
    allow_credentials=True,
    allow_methods=["*"],                        # GET, POST, DELETE, ...
    allow_headers=["*"],                        # incl. Authorization
)

Instrumentator().instrument(app).expose(app)
app.include_router(auth_router)          # adds /auth/register and /auth/login


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/incidents", response_model=IncidentOut, status_code=202) # Changed to 202 Accepted
@limiter.limit("10/minute")
def create_incident(
    request: Request,
    payload: IncidentCreate,
    background_tasks: BackgroundTasks,  # <--- Inject Background Tasks
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # 1. Instantly create the "Pending" incident
    incident = IncidentService.create_incident_async(
        db=db, 
        user_id=current_user.id, 
        payload=payload
    )
    
    # 2. Tell FastAPI to run the AI pipeline in the background AFTER returning the response
    background_tasks.add_task(
        IncidentService.process_incident_background,
        db=db,
        incident_id=incident.id,
        raw_log=payload.raw_log
    )
    
    # 3. Return instantly (takes < 0.1 seconds!)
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

@app.get("/incidents/{incident_id}", response_model=IncidentDetailOut)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),   # 🔒 logged in
):
    incident = db.get(models.Incident, incident_id)
    # 404 if it doesn't exist OR isn't yours (don't leak other users' incidents)
    if incident is None or incident.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Incident not found")

    report = incident.report.content if incident.report else None
    return IncidentDetailOut(
        id=incident.id,
        service=incident.service,
        severity=incident.severity,
        status=incident.status,
        created_at=incident.created_at,
        raw_log=incident.raw_log,
        analysis=incident.analysis,
        report=report,
    )

# the state machine: which statuses you're allowed to move TO, from each status
ALLOWED_TRANSITIONS = {
    "open":          {"investigating", "closed"},
    "investigating": {"resolved", "closed"},
    "resolved":      {"closed", "investigating"},   # allow reopening a resolved incident
    "closed":        set(),                          # closed is final — no moves out
}

@app.patch("/incidents/{incident_id}", response_model=IncidentDetailOut)
def update_incident_status(
    incident_id: int,
    payload: IncidentStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    incident = db.get(models.Incident, incident_id)
    if incident is None or incident.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Incident not found")

    new_status = payload.status
    if new_status != incident.status and new_status not in ALLOWED_TRANSITIONS[incident.status]:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot move from '{incident.status}' to '{new_status}'.",
        )

    incident.status = new_status
    db.commit()
    db.refresh(incident)

    report = incident.report.content if incident.report else None
    return IncidentDetailOut(
        id=incident.id, service=incident.service, severity=incident.severity,
        status=incident.status, created_at=incident.created_at,
        raw_log=incident.raw_log, analysis=incident.analysis, report=report,
    )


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

@app.get("/incidents/{incident_id}/stream")
async def stream_incident_status(
    incident_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Server-Sent Events (SSE) endpoint.
    The frontend connects to this and listens for real-time agent updates.
    """
    # Security: Verify ownership
    incident = db.get(models.Incident, incident_id)
    if incident is None or incident.user_id != current_user.id:
         raise HTTPException(status_code=404, detail="Incident not found")

    async def event_generator():
        # Keep track of which logs we have already sent to the client
        last_log_id = 0
        
        while True:
            # 1. Query the database for ANY new agent logs for this incident
            new_logs = db.query(models.AgentLog).filter(
                models.AgentLog.incident_id == incident_id,
                models.AgentLog.id > last_log_id
            ).order_by(models.AgentLog.id.asc()).all()

            # 2. Yield them to the client
            for log in new_logs:
                # SSE Format: "data: {json}\n\n"
                event_data = {
                    "agent": log.agent_name,
                    "status": log.status,
                    "time": log.execution_time
                }
                yield f"data: {json.dumps(event_data)}\n\n"
                last_log_id = log.id

            # 3. Check if the incident is completely resolved
            current_incident = db.get(models.Incident, incident_id)
            if current_incident.status == "resolved":
                yield "data: {\"status\": \"COMPLETED\"}\n\n"
                break
                
            # Wait 1 second before checking the DB again
            await asyncio.sleep(1)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
