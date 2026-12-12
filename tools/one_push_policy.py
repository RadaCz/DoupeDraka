"""One commit per push on agent/nightly-development — shared CI + local gate logic."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable

NIGHTLY_BRANCH = "agent/nightly-development"
NIGHTLY_REF = f"refs/heads/{NIGHTLY_BRANCH}"
NULL_SHA = "0" * 40
MAX_COMMITS_PER_PUSH = 1


def normalize_sha(sha: str | None) -> str:
    return (sha or "").strip().lower()


def is_null_before(sha: str | None) -> bool:
    """Branch-create or missing before SHA — do not enforce."""
    normalized = normalize_sha(sha)
    return not normalized or normalized == NULL_SHA


def should_enforce_for_ref(ref: str | None) -> bool:
    if not ref:
        return False
    ref = ref.strip()
    if ref == NIGHTLY_REF:
        return True
    if ref == NIGHTLY_BRANCH:
        return True
    return ref.endswith(f"/{NIGHTLY_BRANCH}")


def count_commits_in_push(
    before: str,
    after: str,
    *,
    rev_list_count: Callable[[str, str], int] | None = None,
) -> int:
    """Commits reachable from after but not from before (single push range)."""
    if rev_list_count is not None:
        return rev_list_count(before, after)
    proc = subprocess.run(
        ["git", "rev-list", "--count", f"{before}..{after}"],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"git rev-list --count {before}..{after} failed: {proc.stderr.strip() or proc.stdout.strip()}"
        )
    return int(proc.stdout.strip())


def check_one_push(
    *,
    ref: str | None,
    before: str | None,
    after: str | None,
    rev_list_count: Callable[[str, str], int] | None = None,
) -> str | None:
    """
    Return an error message when the push violates one-commit-per-push, else None.
    """
    if not should_enforce_for_ref(ref):
        return None
    if is_null_before(before):
        return None
    before_n = normalize_sha(before)
    after_n = normalize_sha(after)
    if not after_n:
        return "one-push GATE: missing after SHA"
    try:
        count = count_commits_in_push(before_n, after_n, rev_list_count=rev_list_count)
    except (RuntimeError, ValueError) as exc:
        return f"one-push GATE: cannot count commits ({exc})"
    if count > MAX_COMMITS_PER_PUSH:
        return (
            f"one-push GATE: push advanced {NIGHTLY_BRANCH} by {count} commit(s) "
            f"({before_n[:8]}..{after_n[:8]}); max {MAX_COMMITS_PER_PUSH} per push. "
            "Squash or split into separate pushes so CI evidence is not cancelled mid-run."
        )
    return None