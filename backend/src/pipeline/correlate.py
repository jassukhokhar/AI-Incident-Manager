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

