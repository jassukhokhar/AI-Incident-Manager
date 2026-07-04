# tests/test_phase10_parsing.py
"""Revision test for Phase 10 — Parsing & Normalization deep dive
(multi-format parser strategies, trace/correlation IDs, metric extraction).

Pure functions: NO database, NO API calls, NO quota.

Run from the project root:
    python -m tests.test_phase10_parsing
"""

from src.pipeline.parser import (
    parse_line,
    extract_trace_id,
    extract_metrics,
)
from src.pipeline.correlate import correlate, find_error_traces
from src.pipeline.models import LogEntry


def test_parser_strategies():
    # Format A — bracketed service:  "TS LEVEL [service] message"
    a = parse_line("2026-07-03 14:03:22 ERROR [payment-service] Database timeout")
    assert a["level"] == "ERROR"
    assert a["service"] == "payment-service"
    assert "Database timeout" in a["message"]

    # Format B — colon service:  "TS LEVEL service: message"
    b = parse_line("2026-07-03T14:03:22Z WARN cart-service: cache miss")
    assert b["level"] == "WARN"
    assert b["service"] == "cart-service"

    # JSON line
    j = parse_line('{"ts":"2026-07-03","lvl":"ERROR","svc":"auth","msg":"boom"}')
    assert j["level"] == "ERROR" and j["service"] == "auth" and j["message"] == "boom"

    # Fallback — an unrecognized shape must NOT crash and must keep the raw text.
    f = parse_line("totally unstructured log line")
    assert f["level"] is None
    assert f["message"] == "totally unstructured log line"
    print("  [ok] parser: bracketed / colon / JSON / fallback all handled")


def test_extract_trace_id():
    assert extract_trace_id("processing req-abc123 now") == "abc123"
    assert extract_trace_id("trace=xyz789 started") == "xyz789"
    assert extract_trace_id("request_id=42 done") == "42"
    assert extract_trace_id("no id here") is None
    print("  [ok] trace id: req-/trace=/request_id= captured, none -> None")


def test_extract_metrics():
    m = extract_metrics("Database timeout after 5000ms, HTTP 500, queue 1204 pending")
    assert m["duration_ms"] == 5000
    assert m["status_code"] == 500
    assert m["queue_size"] == 1204
    assert extract_metrics("nothing numeric worth noting") == {}
    print("  [ok] metrics: duration_ms / status_code / queue_size extracted")


def test_correlation():
    # Build entries by hand (LogEntry needs at least line_no + raw).
    entries = [
        LogEntry(line_no=1, raw="a", trace_id="t1", is_error=False),
        LogEntry(line_no=2, raw="b", trace_id="t1", is_error=True),
        LogEntry(line_no=3, raw="c", trace_id="t2", is_error=False),
        LogEntry(line_no=4, raw="d", trace_id=None, is_error=True),   # no trace id
    ]
    traces = correlate(entries)
    assert traces["t1"] == [1, 2]        # same request stitched across lines
    assert traces["t2"] == [3]
    assert None not in traces            # entries without a trace id are ignored

    # Only traces containing an error are "worth investigating".
    assert find_error_traces(entries) == ["t1"]
    print("  [ok] correlate: groups by trace_id; find_error_traces flags errors")


def main():
    print("PHASE 10 - Parsing, Correlation & Metrics")
    test_parser_strategies()
    test_extract_trace_id()
    test_extract_metrics()
    test_correlation()
    print("ALL PHASE 10 TESTS PASSED")


if __name__ == "__main__":
    main()
