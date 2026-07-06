# src/pipeline/normalize.py
"""Stage 3 — Normalize: make parsed fields consistent."""

from datetime import datetime

# Map every messy level spelling to one canonical value.
_LEVEL_MAP = {
    "debug": "DEBUG",
    "info": "INFO", "information": "INFO",
    "warn": "WARNING", "warning": "WARNING",
    "error": "ERROR", "err": "ERROR",
    "fatal": "FATAL", "critical": "FATAL", "crit": "FATAL",
}

# Timestamp formats we know how to read (tried in order).
_TS_FORMATS = [
    "%Y-%m-%d %H:%M:%S,%f",
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M:%SZ",
]


def normalize_level(raw_level: str | None) -> str:
    """warn/WARNING/Warn → 'WARNING'. Unknown → 'UNKNOWN'."""
    if not raw_level:
        return "UNKNOWN"
    return _LEVEL_MAP.get(raw_level.strip().lower(), "UNKNOWN")


def normalize_timestamp(raw_ts: str | None) -> datetime | None:
    """Turn a timestamp string into a real datetime, trying known formats."""
    if not raw_ts:
        return None
    raw_ts = raw_ts.strip()
    for fmt in _TS_FORMATS:
        try:
            return datetime.strptime(raw_ts, fmt)
        except ValueError:
            continue
    return None   # unrecognized format — leave as None rather than crash


def normalize_service(raw_service: str | None) -> str:
    """Lowercase + strip; unknown → 'unknown'."""
    if not raw_service:
        return "unknown"
    return raw_service.strip().lower()
