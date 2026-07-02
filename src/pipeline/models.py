# src/pipeline/models.py  (updated — additions marked 🆕)

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class LogEntry:
    line_no: int
    raw: str
    timestamp: datetime | None = None
    level: str = "UNKNOWN"
    service: str = "unknown"
    message: str = ""
    is_error: bool = False
    trace_id: str | None = None                 # 🆕 correlation ID
    metrics: dict = field(default_factory=dict) # 🆕 extracted numbers


@dataclass
class ProcessedLog:
    entries: list[LogEntry] = field(default_factory=list)
    total_lines: int = 0
    level_counts: dict[str, int] = field(default_factory=dict)
    services: list[str] = field(default_factory=list)
    error_count: int = 0
    traces: dict[str, list[int]] = field(default_factory=dict)  # 🆕 trace_id → line_nos
    time_range: dict = field(default_factory=dict)              # 🆕 {start, end}

    def summary(self) -> dict:
        return {
            "total_lines": self.total_lines,
            "level_counts": self.level_counts,
            "services": self.services,
            "error_count": self.error_count,
            "trace_count": len(self.traces),          # 🆕
            "time_range": self.time_range,            # 🆕
        }
