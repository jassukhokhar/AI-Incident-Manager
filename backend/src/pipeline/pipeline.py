# src/pipeline/pipeline.py  (updated)

from collections import Counter

from src.pipeline.models import LogEntry, ProcessedLog
from src.pipeline.ingest import ingest
from src.pipeline.parser import parse_line, extract_trace_id, extract_metrics
from src.pipeline.normalize import (
    normalize_level, normalize_timestamp, normalize_service,
)
from src.pipeline.correlate import correlate

_ERROR_LEVELS = {"WARNING", "ERROR", "FATAL"}


def process_log(raw_log: str) -> ProcessedLog:
    entries: list[LogEntry] = []

    for line_no, text in ingest(raw_log):
        fields = parse_line(text)
        level = normalize_level(fields["level"])
        message = (fields["message"] or "").strip()
        entry = LogEntry(
            line_no=line_no,
            raw=text,
            timestamp=normalize_timestamp(fields["timestamp"]),
            level=level,
            service=normalize_service(fields["service"]),
            message=message,
            is_error=level in _ERROR_LEVELS,
            trace_id=extract_trace_id(text),        # 🆕
            metrics=extract_metrics(message),       # 🆕
        )
        entries.append(entry)

    # summary stats
    level_counts = Counter(e.level for e in entries)
    services = sorted({e.service for e in entries})
    error_count = sum(1 for e in entries if e.is_error)
    traces = correlate(entries)                     # 🆕

    # time range from the entries that have real timestamps
    timestamps = [e.timestamp for e in entries if e.timestamp]
    time_range = {}
    if timestamps:
        time_range = {
            "start": min(timestamps).isoformat(),
            "end": max(timestamps).isoformat(),
        }

    return ProcessedLog(
        entries=entries,
        total_lines=len(entries),
        level_counts=dict(level_counts),
        services=services,
        error_count=error_count,
        traces=traces,                              # 🆕
        time_range=time_range,                      # 🆕
    )
