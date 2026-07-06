# src/pipeline/correlate.py
"""Correlation — group log entries that share a trace_id."""

from collections import defaultdict
from src.pipeline.models import LogEntry


def correlate(entries: list[LogEntry]) -> dict[str, list[int]]:
    """Return trace_id -> [line numbers], for every entry that has a trace_id.

    This reconstructs the story of each request across services.
    """
    traces: dict[str, list[int]] = defaultdict(list)
    for entry in entries:
        if entry.trace_id:
            traces[entry.trace_id].append(entry.line_no)
    return dict(traces)


def find_error_traces(entries: list[LogEntry]) -> list[str]:
    """Trace IDs that contain at least one error — the ones worth investigating."""
    error_traces = {e.trace_id for e in entries if e.trace_id and e.is_error}
    return sorted(error_traces)
