"""Docs flush buffer — path classifiers and off-window push gate (CI + local).

Aligns with `.github/workflows/ci.yml` job `changes` (`docs_only` output) and
`tools/agent_gates.py` `cost-push` / `docs-buffer-ci`.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

from one_push_policy import (  # noqa: E402
    commit_subject,
    is_null_before,
    list_commits_in_push,
    normalize_sha,
    should_enforce_for_ref,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
BUFFER_ROOT_REL = ".agent/docs-buffer"

# Mirror tree: `.agent/docs-buffer/docs/foo.md` → `docs/foo.md` on flush.
DOCS_ONLY_DIR_PREFIXES = ("docs/", ".cursor/")
DOCS_ONLY_ROOT_FILES = frozenset({"AGENT_CONTRACT.md", "AGENTS.md"})

BUFFERABLE_DIR_PREFIXES = DOCS_ONLY_DIR_PREFIXES
BUFFERABLE_ROOT_FILES = DOCS_ONLY_ROOT_FILES

DAILY_FLUSH_SUBJECT_PREFIX = "docs-rules: daily docs flush"
DOCS_FLUSH_BYPASS_ENV = "DOCS_FLUSH_BYPASS"
WAIT_FOR_DAILY_FLUSH = "wait for daily flush"


def _normalize_repo_path(path: str) -> str:
    p = path.replace("\\", "/")
    if p.startswith("./"):
        p = p[2:]
    return p


def path_is_docs_only_eligible(path: str) -> bool:
    """True when a path alone would count toward a docs-only push (CI `changes` job)."""
    p = _normalize_repo_path(path)
    if p in DOCS_ONLY_ROOT_FILES:
        return True
    return any(p.startswith(prefix) for prefix in DOCS_ONLY_DIR_PREFIXES)


def path_is_bufferable(path: str) -> bool:
    """True when agents may deposit the path under `.agent/docs-buffer/`."""
    return path_is_docs_only_eligible(path)


def files_are_docs_only(files: list[str]) -> bool:
    if not files:
        return False
    return all(path_is_docs_only_eligible(f) for f in files)


def list_files_in_push(before: str, after: str) -> list[str]:
    return _git_diff_name_only(before, after)


def check_docs_buffer_push_gate(
    *,
    ref: str | None,
    before: str | None,
    after: str | None,
    allow_bypass: bool | None = None,
) -> str | None:
    """
    Block docs-only pushes outside the daily flush unless bypass is set (flush tooling only).

    Code-change pushes (non-docs-only file in range) are unaffected.
    """
    if not should_enforce_for_ref(ref):
        return None
    if is_null_before(before):
        return None
    before_n = normalize_sha(before)
    after_n = normalize_sha(after)
    if not after_n:
        return "docs-buffer GATE: missing after SHA"

    try:
        files = list_files_in_push(before_n, after_n)
    except RuntimeError as exc:
        return f"docs-buffer GATE: cannot list push files ({exc})"

    if not files_are_docs_only(files):
        return None

    if allow_bypass is None:
        allow_bypass = os.environ.get(DOCS_FLUSH_BYPASS_ENV) == "1"
    if allow_bypass:
        return None

    try:
        shas = list_commits_in_push(before_n, after_n)
    except RuntimeError as exc:
        return f"docs-buffer GATE: cannot list commits ({exc})"

    for sha in shas:
        subject = commit_subject(sha)
        if subject.startswith(DAILY_FLUSH_SUBJECT_PREFIX):
            continue
        return (
            f"docs-buffer GATE: {WAIT_FOR_DAILY_FLUSH}\n"
            f"  Push touches only bufferable docs paths ({', '.join(DOCS_ONLY_DIR_PREFIXES)} "
            f"and {', '.join(sorted(DOCS_ONLY_ROOT_FILES))}).\n"
            "  Deposit edits under `.agent/docs-buffer/` preserving relative paths "
            "(see `.agent/docs-buffer/README.md`).\n"
            "  Landing: scheduled `.github/workflows/docs-daily-flush.yml` "
            f"(00:00 Europe/Prague ≈ 23:00 UTC cron) or manual `workflow_dispatch`.\n"
            f"  Allowed direct docs-only subject prefix: `{DAILY_FLUSH_SUBJECT_PREFIX}`."
        )
    return None


def _git_diff_name_only(before: str, after: str) -> list[str]:
    proc = subprocess.run(
        ["git", "diff", "--name-only", before, after],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "git diff failed")
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def cmd_ci_classify(ns: argparse.Namespace) -> int:
    before = normalize_sha(ns.before)
    after = normalize_sha(ns.after)
    if is_null_before(before) or not after:
        print("false", end="")
        return 0
    try:
        files = _git_diff_name_only(before, after)
    except RuntimeError:
        print("false", end="")
        return 0
    print("true" if files_are_docs_only(files) else "false", end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Docs buffer path classifier and CI helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ci = sub.add_parser("ci-classify", help="Print true/false for GHA docs_only output")
    p_ci.add_argument("--before", required=True)
    p_ci.add_argument("--after", required=True)

    ns = parser.parse_args(argv)
    if ns.cmd == "ci-classify":
        return cmd_ci_classify(ns)
    return 1


if __name__ == "__main__":
    sys.exit(main())