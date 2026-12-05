"""Run from backend with python -m evaluation.memory_probe against a disposable database."""
import inspect
import os
from unittest.mock import patch

# Explicit opt-in before importing the application's database configuration.
if not os.environ.get("PHASE1_TEST_DATABASE_URL"):
    raise RuntimeError("Set PHASE1_TEST_DATABASE_URL to an empty disposable PostgreSQL database")
os.environ["DATABASE_URL"] = os.environ["PHASE1_TEST_DATABASE_URL"]
os.environ.setdefault("GEMINI_API_KEY", "offline")
os.environ.setdefault("GOOGLE_API_KEY", "offline")

from sqlalchemy import inspect as inspect_db, text
from src.ai import retrieval
from src.db import models
from src.db.database import Base, SessionLocal, engine


def main():
    if inspect_db(engine).get_table_names():
        raise RuntimeError("Probe requires an empty database")
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)
    vector = [1.0] + [0.0] * 767
    with SessionLocal.begin() as db:
        users = [models.User(email=f"fixture{i}@example.invalid", hashed_pw="unused") for i in range(2)]
        db.add_all(users)
        db.flush()
        owner_id = users[0].id
        for label, owner, offset in [
            ("foreign", users[1], 0.01), ("unreviewed", users[0], 0.02),
            ("withdrawn", users[0], 0.03), ("approved", users[0], 0.04),
        ]:
            incident = models.Incident(user_id=owner.id, service="fixture")
            db.add(incident)
            db.flush()
            embedding = vector.copy()
            embedding[1] = offset
            report = models.Report(incident_id=incident.id, summary=label, embedding=embedding)
            db.add(report)
            db.flush()
            if hasattr(models, "MemoryApproval") and label in {"foreign", "approved", "withdrawn"}:
                approval = models.MemoryApproval(report_id=report.id)
                db.add(approval)
                db.flush()
                if label == "withdrawn":
                    db.delete(approval)
    scoped = "owner_id" in inspect.signature(retrieval.recall_similar).parameters
    with patch.object(retrieval, "embed_text", return_value=vector):
        rows = retrieval.recall_similar("fixture", **({"owner_id": owner_id} if scoped else {}))
    labels = [r["summary"] for r in rows]
    print("Returned at k=3:", labels)
    if scoped:
        assert labels == ["approved"], labels
        from fastapi import HTTPException
        import firebase_admin
        # Local fixtures supply the identity. No Firebase or model requests are made.
        os.environ.setdefault("GROQ_API_KEY", "offline")
        with patch.dict(firebase_admin._apps, {"fixture": object()}):
            from src.main import get_incident, review_memory, visible_analysis
        from src.schemas import MemoryReview, IncidentCreate
        from src.services.incident_service import IncidentService
        with SessionLocal() as db:
            owner = db.get(models.User, owner_id)
            target = db.query(models.Report).filter_by(summary="unreviewed").one()
            incident_id = target.incident_id
            try:
                review_memory(incident_id, MemoryReview(approved=True), db, owner)
            except HTTPException as exc:
                assert exc.status_code == 409
            else:
                raise AssertionError("Legacy report became eligible")
            target.content = {"final_report": {"review_required": False}}
            db.commit()
            with patch("src.main.embed_text", return_value=vector):
                review_memory(incident_id, MemoryReview(approved=True), db, owner)
                review_memory(incident_id, MemoryReview(approved=True), db, owner)
            assert get_incident(incident_id, db, owner).memory_approved
            with patch.object(retrieval, "embed_text", return_value=vector):
                assert retrieval.recall_similar("fixture", owner_id=owner_id)[0]["id"] == incident_id
            foreign_owner = db.query(models.User).filter(models.User.id != owner_id).one()
            try:
                review_memory(incident_id, MemoryReview(approved=False), db, foreign_owner)
            except HTTPException as exc:
                assert exc.status_code == 404
            else:
                raise AssertionError("Foreign owner changed approval")
            review_memory(incident_id, MemoryReview(approved=False), db, owner)
            with patch.object(retrieval, "embed_text", return_value=vector):
                assert all(r["id"] != incident_id for r in retrieval.recall_similar("fixture", owner_id=owner_id))
            print("Legacy exclusion, owner review, idempotent approval and subsequent withdrawal passed")
            assert visible_analysis({"past_incidents": [{"id": 999, "summary": "legacy fixture"}]})["past_incidents"] == []
            raw = "fixture started\n\nconnection pool exhausted"
            pending = IncidentService.create_incident_async(db, owner_id, IncidentCreate(service="checkout", raw_log=raw))
            with patch("src.ai.agents.groq_llama_8b") as offline_model:
                offline_model.with_structured_output.return_value.invoke.side_effect = RuntimeError("offline fixture")
                IncidentService.process_incident_background(pending.id, raw)
            db.refresh(pending)
            assert pending.status == "investigating" and pending.severity == "UNKNOWN"
            assert len(pending.agent_logs) == 7 and pending.report.content["final_report"]["review_required"]
            assert not get_incident(pending.id, db, owner).memory_approved
            print("All seven background stages persisted; inconclusive report stayed under investigation")


if __name__ == "__main__":
    main()
