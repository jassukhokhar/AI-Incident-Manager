# src/auth/deps.py
"""Dependencies that identify the current user using Firebase."""
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

# Bulletproof .env loading relative to this file's location (src/auth/deps.py -> backend/.env)
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from firebase_admin import auth as firebase_auth

from src.db.database import get_db
from src.db import models

logger = logging.getLogger(__name__)

# Use HTTPBearer to extract the token from the header
security = HTTPBearer()

# Admin is granted ONLY to this exact (verified) email.
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
if ADMIN_EMAIL:
    ADMIN_EMAIL = ADMIN_EMAIL.strip().lower()

# Reusable generic 401 — never leak the underlying Firebase error to the client.
_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid or expired authentication token",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> models.User:
    """Verify the Firebase JWT, and load/create the matching user in Postgres."""
    token = credentials.credentials

    try:
        # check_revoked=True rejects tokens for users you've disabled/revoked in
        # Firebase, instead of trusting them until natural expiry.
        decoded_token = firebase_auth.verify_id_token(token, check_revoked=True)
    except Exception as e:
        # Log the real reason server-side; return a generic message to the caller.
        logger.warning("Firebase token verification failed: %s", e)
        raise _UNAUTHORIZED

    email = decoded_token.get("email")
    # A token with no email at all is unusable — reject it.
    if not email:
        logger.warning("Rejected token: no email claim")
        raise _UNAUTHORIZED

    # Admin only if an ADMIN_EMAIL is configured AND matches this verified email.
    is_admin = bool(ADMIN_EMAIL) and email.lower() == ADMIN_EMAIL
    print(f"DEBUG BYPASS - email: {email.lower()}, ADMIN_EMAIL: {ADMIN_EMAIL}, is_admin: {is_admin}")
    assigned_role = "admin" if is_admin else "viewer"

    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        # First time we see this verified Firebase user — create their row.
        user = models.User(
            email=email,
            hashed_pw="FIREBASE_MANAGED",
            role=assigned_role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    elif user.role != assigned_role:
        # Keep the stored role in sync with the deterministic email->role rule.
        user.role = assigned_role
        db.commit()
        db.refresh(user)

    return user


