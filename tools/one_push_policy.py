"""Bounded push pairs on agent/nightly-development — shared CI + local gate logic."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable

NIGHTLY_BRANCH = "agent/nightly-development"
NIGHTLY_REF = f"refs/heads/{NIGHTLY_BRANCH}"
NULL_SHA = "0" * 40
MAX_COMMITS_PER_PUSH = 2
DOC_RULES_SUBJECT_PREFIX = "docs-rules:"
PRODUCT_UI_SUBJECT_PREFIX = "product-ui:"
HARNESS_CI_SUBJECT_PREFIX = "harness-ci:"

REPO_ROOT = Path(__file__).resolve().parents[1]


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
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"git rev-list --count {before}..{after} failed: {proc.stderr.strip() or proc.stdout.strip()}"
        )
    return int(proc.stdout.strip())


def list_commits_in_push(
    before: str,
    after: str,
    *,
    rev_list: Callable[[str, str], list[str]] | None = None,
) -> list[str]:
    """Oldest-first commit SHAs in the push range."""
    if rev_list is not None:
        return rev_list(before, after)
    proc = subprocess.run(
        ["git", "rev-list", "--reverse", f"{before}..{after}"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"git rev-list --reverse {before}..{after} failed: "
            f"{proc.stderr.strip() or proc.stdout.strip()}"
        )
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def commit_subject(
    sha: str,
    *,
    subject_for_sha: Callable[[str], str] | None = None,
) -> str:
    if subject_for_sha is not None:
        return subject_for_sha(sha)
    proc = subprocess.run(
        ["git", "log", "-1", "--format=%s", sha],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git log -1 %s {sha} failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc.stdout.strip()


def is_sanctioned_tranche_second_commit(
    first_subject: str,
    second_subject: str,
    *,
    first_sha: str | None = None,
) -> bool:
    """
    Exactly two commits: product/engine/harness slice then docs-rules STATE closure.
    """
    second = second_subject.strip()
    first = first_subject.strip()
    if not second.lower().startswith(DOC_RULES_SUBJECT_PREFIX):
        return False
    if first.lower().startswith(DOC_RULES_SUBJECT_PREFIX):
        return False
    if first_sha:
        short = first_sha[:7]
        if short not in second and short not in first:
            # Closure row must reference product SHA or tranche id in either message.
            if "tranche" not in second.lower() and "closure" not in second.lower():
                return False
    return True


def validate_sanctioned_tranche_commits(
    shas: list[str],
    *,
    subject_for_sha: Callable[[str], str] | None = None,
) -> bool:
    if len(shas) != 2:
        return False
    first_subject = commit_subject(shas[0], subject_for_sha=subject_for_sha)
    second_subject = commit_subject(shas[1], subject_for_sha=subject_for_sha)
    if (
        first_subject.strip().lower().startswith(PRODUCT_UI_SUBJECT_PREFIX)
        and second_subject.strip().lower().startswith(HARNESS_CI_SUBJECT_PREFIX)
    ):
        return True
    return is_sanctioned_tranche_second_commit(
        first_subject,
        second_subject,
        first_sha=shas[0],
    )


def check_one_push(
    *,
    ref: str | None,
    before: str | None,
    after: str | None,
    rev_list_count: Callable[[str, str], int] | None = None,
    rev_list: Callable[[str, str], list[str]] | None = None,
    subject_for_sha: Callable[[str], str] | None = None,
) -> str | None:
    """
    Return an error when the push exceeds one commit or uses an unapproved pair.

    Allowed: 1 commit, or 2 commits forming either a product-ui + harness-ci pair
    or a product slice + docs-rules tranche closure.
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
            f"({before_n[:8]}..{after_n[:8]}); max {MAX_COMMITS_PER_PUSH} per push "
            "(or 1 unless product-ui + harness-ci or slice + docs-rules closure)."
        )
    if count <= 1:
        return None
    try:
        shas = list_commits_in_push(before_n, after_n, rev_list=rev_list)
    except RuntimeError as exc:
        return f"one-push GATE: cannot list commits ({exc})"
    if validate_sanctioned_tranche_commits(shas, subject_for_sha=subject_for_sha):
        return None
    return (
        f"one-push GATE: push advanced {NIGHTLY_BRANCH} by {count} commit(s) "
        f"({before_n[:8]}..{after_n[:8]}) without a sanctioned pair "
        "(product-ui then harness-ci, or slice then docs-rules closure). "
        "Squash unrelated commits or split into separate pushes."
    )


def check_local_commits_ahead(
    shas_oldest_first: list[str],
    *,
    subject_for_sha: Callable[[str], str] | None = None,
) -> str | None:
    """Local gate: commits ahead of origin that would be pushed together."""
    count = len(shas_oldest_first)
    if count <= 1:
        return None
    if count > MAX_COMMITS_PER_PUSH:
        return (
            f"one-push GATE: refusing push with {count} local commit(s) ahead of "
            f"origin/{NIGHTLY_BRANCH}; max {MAX_COMMITS_PER_PUSH} "
            "(or 1 unless product-ui + harness-ci or slice + docs-rules closure)."
        )
    if validate_sanctioned_tranche_commits(shas_oldest_first, subject_for_sha=subject_for_sha):
        return None
    return (
        f"one-push GATE: refusing push with {count} local commit(s) ahead of "
        f"origin/{NIGHTLY_BRANCH} without a sanctioned tranche pair "
        "(product-ui + harness-ci or slice + docs-rules closure). "
        "Squash or push the oldest commit first."
    )
