# src/auth/security.py
"""Password hashing and JWT token creation/verification."""

import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
import bcrypt
from jose import jwt, JWTError

load_dotenv()

# ── Config (from .env — never hardcode secrets) ────────────────────────
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# ── Password functions ─────────────────────────────────────────────────
# We use the `bcrypt` library directly. (passlib is unmaintained and breaks
# with bcrypt 5.x on Python 3.14.) bcrypt only hashes the first 72 bytes,
# so we encode to bytes and let bcrypt handle the salt.
def hash_password(plain: str) -> str:
    """Turn a plain password into a salted bcrypt hash (for storage)."""
    hashed_bytes = bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt())
    return hashed_bytes.decode("utf-8")   # store as text in the DB


def verify_password(plain: str, hashed: str) -> bool:
    """Check a typed password against the stored hash. Never decrypts."""
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ── JWT functions ──────────────────────────────────────────────────────
def create_access_token(user_id: int, role: str) -> str:
    """Create a signed JWT carrying the user's id and role, with an expiry."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(user_id),   # "subject" — standard JWT claim for the user id
        "role": role,
        "exp": expire,         # "expiry" — jose enforces this automatically
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Verify signature + expiry. Returns the payload, or None if invalid."""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None   # tampered, expired, or malformed
