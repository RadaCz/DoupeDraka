#!/usr/bin/env python3
"""Mechanical agent-skill gates (exit non-zero blocks commit/push/edit).

Invoked by the agent before commits/pushes and by .githooks/pre-commit.
Canonical skill text: docs/agent-skills/*.md
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import inspect
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
STAMP_PATH = REPO / ".agent" / "reflection-stamp.json"
LOCAL_REPRO_PATH = REPO / "reports" / "agent-local-repro.json"
BRANCH = "agent/nightly-development"

PRODUCT_UI = "product-ui"
CI_FIX_HINTS = ("ci-fix-only", "harness-ci", "docs-rules")

BACKEND_SURFACE_PREFIX = "alembic/versions/"
BACKEND_SURFACE_EXACT = frozenset({"app/db.py", "app/api.py"})

MONKEYPATCH_API_RE = re.compile(
    r"""monkeypatch\.setattr\(\s*["']app\.api\.(\w+)["']\s*,\s*(\w+)"""
)

SHARED_MODULE_GLOBS = (
    "app/engine/service.py",
    "app/api.py",
    "frontend/src/screens/sharedPlayUI.tsx",
    "frontend/e2e/run-tests.mjs",
    "frontend/e2e/e2e-harness-config.mjs",
    "frontend/e2e/chapter-one-complete-ui-helpers.ts",
    "frontend/e2e/chapter-one-e2e-helpers.ts",
    "docs/NIGHTLY_DEVELOPMENT_STATE.md",
    "AGENTS.md",
    ".github/workflows/ci.yml",
)


def _run(cmd: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd or REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def primary_commit_class(path: str) -> str:
    normalized = path.replace("\\", "/")
    if normalized.startswith("frontend/src/"):
        return PRODUCT_UI
    if normalized.startswith("frontend/e2e/"):
        return "harness-ci"
    if normalized.startswith(".github/workflows/"):
        return "harness-ci"
    if normalized.startswith("docs/") or normalized == "AGENTS.md" or normalized.startswith(".cursor/rules/"):
        return "docs-rules"
    if normalized.startswith("app/") or normalized.startswith("alembic/"):
        return "engine-backend"
    if "test_e2e" in normalized or normalized.startswith("tests/test_e2e"):
        return "harness-ci"
    if normalized.startswith("tests/"):
        return "engine-backend"
    if normalized.startswith("frontend/package"):
        return "harness-ci"
    return "engine-backend"


def staged_paths() -> list[str]:
    proc = _run(["git", "diff", "--cached", "--name-only"])
    if proc.returncode != 0:
        _die(f"git diff --cached failed: {proc.stderr.strip()}")
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def working_tree_paths() -> list[str]:
    proc = _run(["git", "status", "--porcelain"])
    if proc.returncode != 0:
        _die(f"git status failed: {proc.stderr.strip()}")
    out: list[str] = []
    for line in proc.stdout.splitlines():
        if len(line) < 4:
            continue
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        out.append(path.replace("\\", "/"))
    return out


def _normalized(path: str) -> str:
    return path.replace("\\", "/")


def stages_backend_surface(paths: list[str]) -> bool:
    for path in paths:
        n = _normalized(path)
        if n.startswith(BACKEND_SURFACE_PREFIX) or n in BACKEND_SURFACE_EXACT:
            return True
    return False


def list_tests_touching_api_or_db() -> list[str]:
    tests_root = REPO / "tests"
    hits: list[str] = []
    for path in sorted(tests_root.glob("test_*.py")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"\b(from|import)\s+app\.(api|db)\b", text) or "from app import api" in text:
            hits.append(path.relative_to(REPO).as_posix())
    return hits


def verify_alembic_revision_uniqueness() -> list[str]:
    versions = REPO / "alembic" / "versions"
    by_rev: dict[str, str] = {}
    errors: list[str] = []
    for path in sorted(versions.glob("*.py")):
        text = path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r'^revision\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE)
        if not match:
            continue
        rev = match.group(1)
        if rev in by_rev:
            errors.append(f"duplicate Alembic revision {rev!r}: {by_rev[rev]} and {path.name}")
        else:
            by_rev[rev] = path.name
    return errors


def _ast_function_params(node: ast.AST) -> tuple[list[str], list[str], bool, bool]:
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return [], [], False, False
    args = [a.arg for a in node.args.args]
    kwonly = [a.arg for a in node.args.kwonlyargs]
    return args, kwonly, node.args.vararg is not None, node.args.kwarg is not None


def _mock_accepts_target(target_sig: inspect.Signature, mock_node: ast.AST) -> bool:
    pos, kwonly, has_vararg, has_kwarg = _ast_function_params(mock_node)
    if has_vararg or has_kwarg:
        return True
    mock_names = set(pos) | set(kwonly)
    for name, param in target_sig.parameters.items():
        if param.kind is inspect.Parameter.VAR_POSITIONAL:
            continue
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            continue
        if param.kind is inspect.Parameter.KEYWORD_ONLY:
            if name not in mock_names:
                return False
    return True


def verify_api_monkeypatch_mock_signatures() -> list[str]:
    errors: list[str] = []
    repo_str = str(REPO)
    if repo_str not in sys.path:
        sys.path.insert(0, repo_str)
    try:
        api = importlib.import_module("app.api")
    except Exception as exc:  # pragma: no cover
        return [f"could not import app.api for mock signature gate: {exc}"]
    tests_root = REPO / "tests"
    for path in sorted(tests_root.glob("test_*.py")):
        source = path.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        funcs: dict[str, ast.AST] = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs[node.name] = node
            elif isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        funcs[item.name] = item
        for match in MONKEYPATCH_API_RE.finditer(source):
            api_name, mock_name = match.group(1), match.group(2)
            if api_name == "Session":
                continue
            target = getattr(api, api_name, None)
            if target is None or not callable(target):
                continue
            mock_node = funcs.get(mock_name)
            if mock_node is None:
                continue
            try:
                target_sig = inspect.signature(target)
            except (TypeError, ValueError):
                continue
            if not _mock_accepts_target(target_sig, mock_node):
                errors.append(
                    f"{path.name}: mock {mock_name!r} for app.api.{api_name} "
                    "does not accept current keyword-only parameters"
                )
    return errors


def cmd_backend_surface(_: argparse.Namespace) -> int:
    paths = staged_paths()
    if not stages_backend_surface(paths):
        return 0
    errors = verify_alembic_revision_uniqueness()
    errors.extend(verify_api_monkeypatch_mock_signatures())
    if errors:
        _die(
            "backend-surface GATE (blast-radius #2):\n"
            + "\n".join(f"  - {e}" for e in errors)
        )
    touched = list_tests_touching_api_or_db()
    print(
        "backend-surface OK: Alembic revisions unique; API monkeypatch mocks compatible.\n"
        f"  Tests importing app.api / app.db ({len(touched)}): "
        + ", ".join(touched[:8])
        + ("…" if len(touched) > 8 else "")
    )
    return 0


def cmd_clean_commit(ns: argparse.Namespace) -> int:
    paths = staged_paths()
    if not paths:
        return 0
    by_class: dict[str, list[str]] = {}
    for path in paths:
        cls = primary_commit_class(path)
        by_class.setdefault(cls, []).append(path)
    if len(by_class) > 1 and not (by_class.keys() <= {"docs-rules", "engine-backend"}):
        _die(
            "clean-commit GATE: one commit class per commit (docs/agent-skills/clean-commits.md).\n"
            + "\n".join(f"  {k}: {v}" for k, v in sorted(by_class.items()))
        )
    return cmd_backend_surface(ns)


def _origin_tip_sha() -> str | None:
    proc = _run(["git", "rev-parse", f"origin/{BRANCH}"])
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def _latest_ci_conclusion(head_sha: str) -> str | None:
    proc = _run(
        [
            "gh", "run", "list",
            "--workflow=ci.yml",
            f"--branch={BRANCH}",
            "-L", "5",
            "--json", "conclusion,headSha,status",
        ]
    )
    if proc.returncode != 0:
        return None
    try:
        runs = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None
    for run in runs:
        if run.get("headSha", "").startswith(head_sha[:12]) or run.get("headSha") == head_sha:
            if run.get("status") == "completed":
                return run.get("conclusion")
            return "in_progress"
    return "unknown"


def _is_repair_only(paths: list[str]) -> bool:
    if not paths:
        return False
    for path in paths:
        if path.startswith("docs/NIGHTLY_DEVELOPMENT_STATE"):
            continue
        cls = primary_commit_class(path)
        if cls in ("harness-ci", "docs-rules"):
            continue
        if cls == "engine-backend" and "test" in path:
            continue
        if cls == PRODUCT_UI or cls == "engine-backend":
            return False
    return True


def cmd_stability_gate(ns: argparse.Namespace) -> int:
    tip = _origin_tip_sha() or _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    conclusion = _latest_ci_conclusion(tip)
    paths = working_tree_paths() if ns.working_tree else staged_paths()
    if conclusion not in ("failure", "cancelled"):
        return 0
    if _is_repair_only(paths):
        return 0
    if not paths:
        return 0
    _die(
        "stability-gate BLOCK: CI is red on origin tip "
        f"({tip[:8]}…, conclusion={conclusion}).\n"
        "  Only ci-fix-only / harness-ci / STATE classification allowed until green.\n"
        f"  Blocked paths: {paths[:12]}{'…' if len(paths) > 12 else ''}\n"
        "  Record explicit owner approval in chat to override (do not bypass silently)."
    )
    return 1


def _matches_shared(path: str) -> bool:
    normalized = path.replace("\\", "/")
    for pattern in SHARED_MODULE_GLOBS:
        if normalized == pattern or normalized.endswith("/" + pattern):
            return True
        if pattern.endswith(".py") and normalized == pattern:
            return True
    if re.match(r"frontend/e2e/(run-tests|e2e-harness-config|chapter-one-.*-helpers)", normalized):
        return True
    return False


def cmd_reflection_require(_: argparse.Namespace) -> int:
    paths = working_tree_paths() + staged_paths()
    shared = sorted({p for p in paths if _matches_shared(p)})
    if not shared:
        return 0
    if not STAMP_PATH.is_file():
        _die(
            "pre-action-reflection GATE: shared modules touched without reflection stamp.\n"
            f"  Post reflection block in chat, then run:\n"
            f"    python tools/agent_gates.py reflection-stamp --paths {' '.join(shared)}\n"
            f"  Touched: {shared}"
        )
    try:
        stamp = json.loads(STAMP_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"reflection stamp unreadable: {exc}")
    stamped = set(stamp.get("paths") or [])
    missing = [p for p in shared if p not in stamped]
    if missing:
        _die(
            "pre-action-reflection GATE: stamp does not cover current shared edits.\n"
            f"  Missing from stamp: {missing}\n"
            f"  Re-run reflection-stamp with full path list."
        )
    return 0


def cmd_reflection_stamp(ns: argparse.Namespace) -> int:
    paths = [p.replace("\\", "/") for p in ns.paths]
    STAMP_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "paths": paths,
        "digest": hashlib.sha256("\n".join(sorted(paths)).encode()).hexdigest()[:16],
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    STAMP_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"reflection stamp written: {STAMP_PATH} ({len(paths)} paths)")
    return 0


def cmd_local_repro_mark(ns: argparse.Namespace) -> int:
    LOCAL_REPRO_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "failure_class": ns.failure_class,
        "command": ns.command,
        "head_sha": _run(["git", "rev-parse", "HEAD"]).stdout.strip(),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    LOCAL_REPRO_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"local repro marked: {LOCAL_REPRO_PATH}")
    return 0


def cmd_cost_push(_: argparse.Namespace) -> int:
    if not LOCAL_REPRO_PATH.is_file():
        return 0
    try:
        repro = json.loads(LOCAL_REPRO_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return 0
    head = _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    if repro.get("head_sha") != head:
        return 0
    staged = staged_paths()
    if staged and not _is_repair_only(staged):
        _die(
            "cost-awareness GATE: push blocked — local reproduction exists for this tip "
            f"({repro.get('failure_class')}).\n"
            f"  Fix locally first or clear {LOCAL_REPRO_PATH} after addressing root cause.\n"
            f"  Repro command: {repro.get('command')}"
        )
    return 0


def cmd_pre_commit(_: argparse.Namespace) -> int:
    code = cmd_clean_commit(_)
    if code != 0:
        return code
    return cmd_cost_push(_)


def _die(msg: str) -> None:
    print(msg, file=sys.stderr)
    sys.exit(1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Agent skill mechanical gates")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("clean-commit", help="Block mixed commit classes (pre-commit)")
    p_stab = sub.add_parser("stability-gate", help="Block product work on red CI tip")
    p_stab.add_argument("--working-tree", action="store_true", help="Check WT not only staged")

    sub.add_parser("reflection-require", help="Require stamp before shared-module edits")
    p_stamp = sub.add_parser("reflection-stamp", help="Record reflection after chat post")
    p_stamp.add_argument("--paths", nargs="+", required=True)

    p_mark = sub.add_parser("local-repro-mark", help="Mark local repro (blocks naive push)")
    p_mark.add_argument("--failure-class", required=True)
    p_mark.add_argument("--command", required=True)

    sub.add_parser("cost-push", help="Block push when local repro file matches HEAD")
    sub.add_parser("pre-commit", help="Hook entry: clean-commit + cost-push")
    sub.add_parser(
        "backend-surface",
        help="Alembic uniqueness + API mock signatures when alembic/db/api staged",
    )

    ns = parser.parse_args()
    handlers = {
        "clean-commit": cmd_clean_commit,
        "backend-surface": cmd_backend_surface,
        "stability-gate": cmd_stability_gate,
        "reflection-require": cmd_reflection_require,
        "reflection-stamp": cmd_reflection_stamp,
        "local-repro-mark": cmd_local_repro_mark,
        "cost-push": cmd_cost_push,
        "pre-commit": cmd_pre_commit,
    }
    return handlers[ns.cmd](ns)


if __name__ == "__main__":
    sys.exit(main())