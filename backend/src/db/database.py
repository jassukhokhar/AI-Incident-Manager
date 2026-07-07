# src/db/database.py
"""Database connection: engine, session factory, and the get_db dependency."""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()  # read .env so we can get DATABASE_URL

# Format: postgresql://<user>:<password>@<host>:<port>/<database_name>
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:PASS@localhost:5432/incidents",
)

# The Engine manages the connection pool to Postgres (created once, app-wide).
# echo prints every SQL statement (incl. raw log/PII payloads) to stdout, so it
# must NOT be on by default. Enable only when SQL_ECHO=true in the environment.
SQL_ECHO = os.getenv("SQL_ECHO", "false").lower() == "true"
engine = create_engine(DATABASE_URL, echo=SQL_ECHO)

# A factory that produces new Session objects (one per request).
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# All models inherit from this Base — it collects the table definitions.
class Base(DeclarativeBase):
    pass


# FastAPI dependency: opens a session, hands it to the endpoint, guarantees close.
def get_db():
    db = SessionLocal()
    try:
        yield db          # the endpoint uses this session
    finally:
        db.close()        # always runs, even if the endpoint errors
