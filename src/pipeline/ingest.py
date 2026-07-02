# src/pipeline/ingest.py
"""Stage 1 — Ingest: turn a raw log blob into a stream of (line_no, text)."""

from collections.abc import Iterator


def ingest(raw_log: str) -> Iterator[tuple[int, str]]:
    """Yield (line_number, stripped_line) for each non-blank line.

    A generator — processes one line at a time so a huge file never
    has to sit fully in memory at once (streaming).
    """
    for i, line in enumerate(raw_log.splitlines(), start=1):
        stripped = line.strip()
        if stripped:                 # skip blank lines
            yield i, stripped
