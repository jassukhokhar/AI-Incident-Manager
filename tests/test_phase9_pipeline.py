# tests/test_phase9_pipeline.py
"""Revision test for Phase 9 — Log Processing Pipeline (ingest + normalize + assemble).

Pure functions: NO database, NO API calls, NO quota.

Run from the project root:
    python -m tests.test_phase9_pipeline
"""

from datetime import datetime

from src.pipeline.ingest import ingest
from src.pipeline.normalize import (
    normalize_level,
    normalize_timestamp,
    normalize_service,
)
from src.pipeline.pipeline import process_log


def test_ingest_skips_blanks_and_numbers_lines():
    raw = "first line\n\n   \nsecond line"
    pairs = list(ingest(raw))
    # Blank / whitespace-only lines are dropped; numbering starts at 1 and
    # counts ORIGINAL line positions (so 'second line' keeps its real place).
    assert pairs[0] == (1, "first line")
    assert pairs[-1][1] == "second line"
    assert all(text.strip() == text for _, text in pairs)   # already stripped
    print("  [ok] ingest: blanks skipped, lines stripped + numbered")


def test_normalize_level_canonicalizes():
    assert normalize_level("warn") == "WARNING"
    assert normalize_level("WARNING") == "WARNING"
    assert normalize_level("critical") == "FATAL"      # critical -> FATAL
    assert normalize_level("err") == "ERROR"
    assert normalize_level(None) == "UNKNOWN"
    assert normalize_level("banana") == "UNKNOWN"       # unknown word -> UNKNOWN
    print("  [ok] normalize_level: messy spellings -> canonical levels")


def test_normalize_service_and_timestamp():
    assert normalize_service("  Payment-Service ") == "payment-service"
    assert normalize_service(None) == "unknown"

    ts = normalize_timestamp("2026-07-03 14:03:22")
    assert isinstance(ts, datetime) and ts.year == 2026 and ts.hour == 14
    assert normalize_timestamp("not-a-date") is None    # bad format -> None, no crash
    assert normalize_timestamp(None) is None
    print("  [ok] normalize service + timestamp (bad input -> safe defaults)")


def test_process_log_end_to_end():
    raw = (
        "2026-07-03 14:03:22 ERROR [payment-service] Database timeout after 5000ms\n"
        "2026-07-03 14:03:23 INFO [payment-service] Retry scheduled\n"
        "2026-07-03 14:03:24 CRITICAL [payment-service] Connection pool exhausted"
    )
    result = process_log(raw)

    assert result.total_lines == 3
    assert result.services == ["payment-service"]
    assert result.level_counts.get("ERROR") == 1
    assert result.level_counts.get("FATAL") == 1        # CRITICAL normalized -> FATAL
    assert result.level_counts.get("INFO") == 1
    # error_count counts WARNING/ERROR/FATAL -> here ERROR + FATAL = 2
    assert result.error_count == 2
    # summary() is the dict the AI actually receives
    summary = result.summary()
    assert summary["total_lines"] == 3 and summary["error_count"] == 2
    print("  [ok] process_log: counts levels, services, errors; summary() shape")


def main():
    print("PHASE 9 - Log Processing Pipeline")
    test_ingest_skips_blanks_and_numbers_lines()
    test_normalize_level_canonicalizes()
    test_normalize_service_and_timestamp()
    test_process_log_end_to_end()
    print("ALL PHASE 9 TESTS PASSED")


if __name__ == "__main__":
    main()
