"""Docs path classification and STATE tip-chase protection (CI + local).

Aligns with `.github/workflows/ci.yml` job `changes` (`docs_only` output) and
`tools/agent_gates.py` `cost-push` / `docs-buffer-ci`.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

REPO_ROOT = Path(__file__).resolve().parents[1]
NIGHTLY_BRANCH = "agent/nightly-development"
NIGHTLY_REF = f"refs/heads/{NIGHTLY_BRANCH}"
NULL_SHA = "0" * 40
BUFFER_ROOT_REL = ".agent/docs-buffer"

# Mirror tree: `.agent/docs-buffer/docs/foo.md` → `docs/foo.md` on flush.
DOCS_ONLY_DIR_PREFIXES = ("docs/", ".cursor/")
DOCS_ONLY_ROOT_FILES = frozenset({"AGENT_CONTRACT.md", "AGENTS.md"})

BUFFERABLE_DIR_PREFIXES = DOCS_ONLY_DIR_PREFIXES
BUFFERABLE_ROOT_FILES = DOCS_ONLY_ROOT_FILES

BUFFER_FLUSH_SUBJECT_PREFIX = "docs-rules: buffered docs"
STATE_PATH = "docs/NIGHTLY_DEVELOPMENT_STATE.md"
STATE_TIP_ROW = "| **Branch tip** |"


def normalize_sha(sha: str | None) -> str:
    return (sha or "").strip().lower()


def is_null_before(sha: str | None) -> bool:
    normalized = normalize_sha(sha)
    return not normalized or normalized == NULL_SHA


def should_enforce_for_ref(ref: str | None) -> bool:
    if not ref:
        return False
    normalized = ref.strip()
    return normalized in {NIGHTLY_BRANCH, NIGHTLY_REF} or normalized.endswith(f"/{NIGHTLY_BRANCH}")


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
) -> str | None:
    """
    Block a docs-only push whose sole purpose is advancing the STATE tip row.

    Substantive docs-only changes and any docs changes batched with code are
    allowed. No commit count, order, subject, or flush window is part of this gate.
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
    normalized_files = [_normalize_repo_path(path) for path in files]
    if normalized_files != [STATE_PATH]:
        return None
    try:
        diff = _git_diff_unified_zero(before_n, after_n, STATE_PATH)
    except RuntimeError as exc:
        return f"docs-buffer GATE: cannot inspect STATE diff ({exc})"
    changed_lines = [
        line[1:].strip()
        for line in diff.splitlines()
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))
    ]
    if changed_lines and all(line.startswith(STATE_TIP_ROW) for line in changed_lines):
        return (
            "docs-buffer GATE: STATE tip-chase only.\n"
            "  The push changes only the volatile branch-tip row in "
            f"`{STATE_PATH}`. Do not create a commit just to chase HEAD; "
            "record substantive stage outcomes with the related work or retain the existing snapshot."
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


def _git_diff_unified_zero(before: str, after: str, path: str) -> str:
    proc = subprocess.run(
        ["git", "diff", "--unified=0", before, after, "--", path],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "git diff failed")
    return proc.stdout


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
