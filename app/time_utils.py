"""Naive UTC timestamps for DB columns (SQLite / PostgreSQL without timestamptz)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def utc_now_plus(**kwargs) -> datetime:
    return utc_now() + timedelta(**kwargs)