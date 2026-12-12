#!/usr/bin/env python3
"""Apply `.agent/docs-buffer/` mirror tree → repo paths; daily flush commit helper."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

from docs_buffer_policy import (  # noqa: E402
    BUFFER_ROOT_REL,
    DAILY_FLUSH_SUBJECT_PREFIX,
    DOCS_FLUSH_BYPASS_ENV,
    path_is_bufferable,
)

REPO = Path(__file__).resolve().parents[1]
BUFFER_ROOT = REPO / BUFFER_ROOT_REL
README_NAME = "README.md"


def _run(argv: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        argv,
        cwd=REPO,
        capture_output=True,
        text=True,
        check=check,
    )


def buffered_files() -> list[Path]:
    if not BUFFER_ROOT.is_dir():
        return []
    out: list[Path] = []
    for path in BUFFER_ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(BUFFER_ROOT)
        if rel.parts and rel.parts[-1] == README_NAME and len(rel.parts) == 1:
            continue
        if rel.name == README_NAME and len(rel.parts) > 1:
            continue
        out.append(path)
    return sorted(out)


def deposit(paths: list[str]) -> int:
    for raw in paths:
        src = (REPO / raw).resolve()
        if not src.is_file():
            print(f"docs-flush: missing file: {raw}", file=sys.stderr)
            return 1
        try:
            rel = src.relative_to(REPO)
        except ValueError:
            print(f"docs-flush: path outside repo: {raw}", file=sys.stderr)
            return 1
        rel_posix = rel.as_posix()
        if not path_is_bufferable(rel_posix):
            print(f"docs-flush: not bufferable: {rel_posix}", file=sys.stderr)
            return 1
        dest = BUFFER_ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        print(f"deposited {rel_posix} → {BUFFER_ROOT_REL}/{rel_posix}")
    return 0


def apply_buffer() -> list[str]:
    """Copy buffer mirror into repo; return repo-relative paths touched."""
    touched: list[str] = []
    for src in buffered_files():
        rel = src.relative_to(BUFFER_ROOT)
        rel_posix = rel.as_posix()
        if not path_is_bufferable(rel_posix):
            continue
        dest = REPO / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        touched.append(rel_posix)
    return touched


def clear_buffer_contents() -> None:
    if not BUFFER_ROOT.is_dir():
        return
    for path in sorted(BUFFER_ROOT.rglob("*"), reverse=True):
        if path == BUFFER_ROOT:
            continue
        if path.is_file() and path.name == README_NAME and path.parent == BUFFER_ROOT:
            continue
        if path.is_file():
            path.unlink()
        elif path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass


def flush_commit_message(*, day_label: str | None = None) -> str:
    if day_label:
        return f"{DAILY_FLUSH_SUBJECT_PREFIX} ({day_label})"
    utc_day = datetime.now(timezone.utc).strftime("%Y-%m-%d UTC")
    return f"{DAILY_FLUSH_SUBJECT_PREFIX} ({utc_day})"


def cmd_status(_: argparse.Namespace) -> int:
    files = buffered_files()
    if not files:
        print("docs-buffer: empty")
        return 0
    for path in files:
        print(path.relative_to(BUFFER_ROOT).as_posix())
    print(f"({len(files)} file(s))")
    return 0


def cmd_apply(_: argparse.Namespace) -> int:
    touched = apply_buffer()
    if not touched:
        print("docs-buffer: nothing to apply")
        return 0
    for rel in touched:
        print(f"applied {rel}")
    return 0


def cmd_flush(ns: argparse.Namespace) -> int:
    touched = apply_buffer()
    if not touched:
        print("docs-buffer: empty — skip commit")
        return 0

    import os

    os.environ[DOCS_FLUSH_BYPASS_ENV] = "1"

    stage = ["git", "add", "--"]
    stage.extend(touched)
    proc = _run(stage, check=False)
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        return proc.returncode

    msg = flush_commit_message(day_label=ns.day_label)
    commit = _run(["git", "commit", "-m", msg], check=False)
    if commit.returncode != 0:
        if "nothing to commit" in (commit.stdout + commit.stderr).lower():
            print("docs-buffer: nothing to commit after apply")
            clear_buffer_contents()
            return 0
        print(commit.stderr or commit.stdout, file=sys.stderr)
        return commit.returncode

    clear_buffer_contents()
    print(msg)
    return 0


def cmd_deposit(ns: argparse.Namespace) -> int:
    return deposit(ns.paths)


def main() -> int:
    parser = argparse.ArgumentParser(description="Docs buffer deposit / flush tooling")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="List mirrored paths waiting in the buffer")
    sub.add_parser("apply", help="Copy buffer into repo tree (no commit)")
    p_flush = sub.add_parser("flush", help="Apply buffer, single docs-rules commit, clear buffer")
    p_flush.add_argument(
        "--day-label",
        help="Optional parenthetical in commit subject (default: UTC calendar day)",
    )
    p_dep = sub.add_parser("deposit", help="Copy repo paths into buffer mirror")
    p_dep.add_argument("paths", nargs="+", help="Repo-relative bufferable paths")

    ns = parser.parse_args()
    handlers = {
        "status": cmd_status,
        "apply": cmd_apply,
        "flush": cmd_flush,
        "deposit": cmd_deposit,
    }
    return handlers[ns.cmd](ns)


if __name__ == "__main__":
    sys.exit(main())