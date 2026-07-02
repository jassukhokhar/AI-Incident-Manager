# src/pipeline/parser.py
"""Stage 2 — Parse: turn one raw line into fields, trying several strategies.

Strategy pattern: try each parser in order; the first that matches wins.
A guaranteed fallback means we NEVER crash and NEVER lose a line.
"""

import json
import re

# ── Correlation / trace ID: matches [req-abc123], (trace=xyz), request_id=... ──
_TRACE_PATTERN = re.compile(
    r"(?:req[-_]|trace[=:]?|request[_-]?id[=:]?)\s*(?P<trace_id>[\w-]+)",
    re.IGNORECASE,
)

# ── Numeric metrics hidden in the message text ─────────────────────────
_METRIC_PATTERNS = {
    "duration_ms": re.compile(r"(\d+)\s*ms\b", re.IGNORECASE),
    "status_code": re.compile(r"\b(?:HTTP|status)\s*(\d{3})\b", re.IGNORECASE),
    "queue_size":  re.compile(r"queue\D*(\d+)", re.IGNORECASE),
}

# ── Format A: "2026-07-01 14:03:22 ERROR [payment] message" ─────────────
_FORMAT_BRACKETED = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}[.,]?\d*Z?)\s+"
    r"(?P<level>[A-Za-z]+)\s+"
    r"\[(?P<service>[\w-]+)\]\s+"
    r"(?P<message>.*)$"
)

# ── Format B: "2026-07-01T14:03:22Z ERROR payment: message" ─────────────
_FORMAT_COLON = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}[.,]?\d*Z?)\s+"
    r"(?P<level>[A-Za-z]+)\s+"
    r"(?P<service>[\w-]+):\s+"
    r"(?P<message>.*)$"
)


def _parse_json(text: str) -> dict | None:
    if not text.startswith("{"):
        return None
    try:
        d = json.loads(text)
    except json.JSONDecodeError:
        return None
    return {
        "timestamp": d.get("ts") or d.get("timestamp"),
        "level": d.get("lvl") or d.get("level"),
        "service": d.get("svc") or d.get("service"),
        "message": d.get("msg") or d.get("message", ""),
    }


def _parse_regex(pattern):
    """Build a strategy function from a compiled regex pattern."""
    def strategy(text: str) -> dict | None:
        m = pattern.match(text)
        return m.groupdict() if m else None
    return strategy


def _parse_fallback(text: str) -> dict:
    """Always succeeds — keeps the raw text so nothing is ever lost."""
    return {"timestamp": None, "level": None, "service": None, "message": text}


# Ordered list of strategies (JSON first, then formats, fallback last).
_STRATEGIES = [
    _parse_json,
    _parse_regex(_FORMAT_BRACKETED),
    _parse_regex(_FORMAT_COLON),
]


def extract_trace_id(text: str) -> str | None:
    m = _TRACE_PATTERN.search(text)
    return m.group("trace_id") if m else None


def extract_metrics(message: str) -> dict:
    metrics = {}
    for name, pattern in _METRIC_PATTERNS.items():
        m = pattern.search(message)
        if m:
            metrics[name] = int(m.group(1))
    return metrics


def parse_line(text: str) -> dict:
    """Try each strategy in order; return the first success, else fallback."""
    for strategy in _STRATEGIES:
        result = strategy(text)
        if result is not None:
            return result
    return _parse_fallback(text)
