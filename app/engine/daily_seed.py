"""Daily seed utilities — deterministic dungeon runs for seeded/daily challenges."""
from __future__ import annotations

from datetime import date


def today_seed() -> int:
    """
    Returns today's date as an integer (YYYYMMDD).
    All players on the same day receive the same seed — identical encounter tables.
    """
    d = date.today()
    return d.year * 10000 + d.month * 100 + d.day


def seed_for_date(d: date) -> int:
    """Convert an arbitrary date to its seed integer."""
    return d.year * 10000 + d.month * 100 + d.day


def run_label_for_seed(seed: int) -> str:
    """
    Human-readable label for a seeded run.
    Example: 20261202 → "Daily Dungeon — 2026-12-02"
    """
    year = seed // 10000
    month = (seed % 10000) // 100
    day = seed % 100
    return f"Daily Dungeon — {year}-{month:02d}-{day:02d}"