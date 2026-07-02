# src/db/database.py
"""Database connection: engine, session factory, and the get_db dependency."""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session

load_dotenv()  # read .env so we can get DATABASE_URL

# Format: postgresql://<user>:<password>@<host>:<port>/<database_name>
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/incidents",
)

# The Engine manages the connection pool to Postgres (created once, app-wide).
engine = create_engine(DATABASE_URL, echo=True)  # echo=True prints SQL (dev only)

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
