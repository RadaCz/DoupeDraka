#!/usr/bin/env python3
"""Mechanical agent-skill gates for local commits and remote integration.

Invoked by the agent before commits/pushes and by .githooks/pre-commit.
Canonical skill text: docs/agent-skills/*.md

Gate rev 2025-12-16: reject docs-rules-only staging (parity with docs-state-only; tip ef9afa6).
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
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
DOD_STAMP_PATH = REPO / ".agent" / "dod-commit-stamp.json"
QUALITY_GATE_16_PATH = REPO / "docs" / "quality-gate-16-spine.json"
QUEUE_DOD_CONTRACTS_PATH = REPO / "docs" / "queue-dod-contracts.json"
QUEUE_DOD_ITEM_IDS = tuple(str(i) for i in range(17, 31))
LOCAL_REPRO_PATH = REPO / "reports" / "agent-local-repro.json"
BRANCH = "agent/nightly-development"
NIGHTLY_REF = f"refs/heads/{BRANCH}"
_TOOLS = REPO / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
import gh_with_env  # noqa: E402
from docs_buffer_policy import check_docs_buffer_push_gate  # noqa: E402

DOD_META_PATHS = frozenset(
    {
        "docs/queue-dod-contracts.json",
        "docs/quality-gate-16-spine.json",
        "docs/friend-player-journey-beats.json",
        "docs/NIGHTLY_DEVELOPMENT_STATE.md",
        "docs/agent-skills/definition-of-done.md",
        ".cursor/rules/definition-of-done.mdc",
        "tools/agent_gates.py",
        "tools/validate_coordinator_task.py",
        "tools/coordinator_task_spawn.py",
        "tests/test_agent_gates.py",
        "tests/test_validate_coordinator_task.py",
        "tests/test_quality_gate_16_spine.py",
        "tests/test_friend_player_journey_beats_registry.py",
        "tests/test_friend_player_assertion_intent_audit.py",
        "docs/friend-player-assertion-intent-audit.json",
        "docs/friend-player-scene-first-ux-contract.json",
        "tests/test_friend_player_scene_first_ux_contract.py",
        "docs/friend-player-location-plates-inventory.json",
        "tests/test_friend_player_location_plates_inventory.py",
        "docs/cpe-item-23-scene-first-play-evidence.json",
        "tests/test_cpe_scene_first_play_item23_evidence.py",
        "tests/test_chapter_one_english_critical_paths.py",
    }
)

FRIEND_PLAYER_BEATS_PATH = REPO / "docs" / "friend-player-journey-beats.json"
FRIEND_PLAYER_ASSERTION_INTENT_PATH = REPO / "docs" / "friend-player-assertion-intent-audit.json"
FRIEND_PLAYER_SCENE_FIRST_UX_PATH = REPO / "docs" / "friend-player-scene-first-ux-contract.json"
FRIEND_PLAYER_LOCATION_PLATES_PATH = REPO / "docs" / "friend-player-location-plates-inventory.json"
CPE_ITEM_23_SCENE_FIRST_PLAY_PATH = REPO / "docs" / "cpe-item-23-scene-first-play-evidence.json"

PRODUCT_IMPLEMENTATION_PREFIXES = (
    "frontend/src/",
    "app/",
    "localization/",
    "tests/",
    "frontend/e2e/",
)

# EXECUTION_SEQUENCE SRD import tranches (rows 1–10) — not Friends queue items 17–30.
SRD_IMPORT_LAYER_PREFIXES = (
    "app/engine/srd_",
    "data/srd/srd51_",
    "scripts/extract_srd51_",
    "tests/test_srd_",
)
SRD_IMPORT_LAYER_EXACT = frozenset({"coordinator-task-payload.json"})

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
    ".github/workflows/ci-verify.yml",
)


def _run(cmd: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd or REPO,
        capture_output=True,
        text=True,
        check=False,
    )


CONTRACT_TEST_PATH_PREFIXES = (
    "tests/test_open_intent_architecture.py",
    "tests/test_agent_gates.py",
    "tests/test_ci_autoadvance_execution_sequence.py",
    "tests/test_ci_workflow_run_chain.py",
    "tests/test_backend_postgres_ci_contract.py",
    "tests/test_postgres_billing_job_contract.py",
    "tests/test_dependency_audit.py",
    "tests/test_validate_coordinator_task.py",
    "tests/test_docs_invariants.py",
    "tests/test_docs_flush_buffer.py",
    "tests/test_srd_hook_graph.py",
    "tests/test_chapter_one_encounter_budget.py",
    "tests/test_mechanical_registry.py",
    "tests/test_quality_gate_16",
    "tests/test_friend_player_",
    "tests/test_rate_limit_route_gate.py",
    "tests/fixtures/coordinator-task/",
)


def primary_commit_class(path: str) -> str:
    normalized = path.replace("\\", "/")
    if normalized.startswith("frontend/src/"):
        return PRODUCT_UI
    if normalized in (
        "tools/agent_gates.py",
        "tools/ci_autoadvance_execution_sequence.py",
        "tools/coordinator_task_spawn.py",
        "tools/validate_coordinator_task.py",
        "tools/docs_buffer_policy.py",
        "tools/docs_flush.py",
        "coordinator-task-payload.json",
        # Retain classes for deleted-path diffs while the policy removal lands.
        "tools/one_push_policy.py",
        "tools/assert-project-runtime.mjs",
        ".gitignore",
    ) or normalized.startswith(".githooks/"):
        return "harness-ci"
    for prefix in CONTRACT_TEST_PATH_PREFIXES:
        if normalized.startswith(prefix) or normalized == prefix:
            return "harness-ci"
    if normalized.startswith("frontend/e2e/"):
        return "harness-ci"
    if normalized.startswith(".github/workflows/"):
        return "harness-ci"
    if (
        normalized.startswith("docs/")
        or normalized.startswith(".agent/docs-buffer/")
        or normalized == "AGENTS.md"
        or normalized == "AGENT_CONTRACT.md"
        or normalized.startswith(".cursor/agents/")
        or normalized.startswith(".cursor/rules/")
        or normalized.startswith("design/")
    ):
        return "docs-rules"
    if normalized.startswith("app/") or normalized.startswith("alembic/"):
        return "engine-backend"
    if "test_e2e" in normalized or normalized.startswith("tests/test_e2e"):
        return "harness-ci"
    if normalized == "tests/test_one_push_policy.py":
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


NIGHTLY_STATE_DOC = "docs/NIGHTLY_DEVELOPMENT_STATE.md"

DOCS_STATE_ONLY_GATE_MSG = (
    "clean-commit GATE: docs-state-only commits are forbidden (owner directive).\n"
    "  Do not commit staged files that are only NIGHTLY_DEVELOPMENT_STATE / snapshot tip-CI lines.\n"
    "  Update STATE in the same commit as product, engine, or harness-ci paths "
    "(see SHARED rules in tools/agent_gates.py)."
)


def is_nightly_state_path(path: str) -> bool:
    return _normalized(path) == NIGHTLY_STATE_DOC


def is_state_carry_along_path(path: str) -> bool:
    """STATE (and buffer mirror) may ride with a substantive commit without forcing docs-rules."""
    n = _normalized(path)
    if n == NIGHTLY_STATE_DOC:
        return True
    if n.startswith(".agent/docs-buffer/") and "NIGHTLY_DEVELOPMENT_STATE" in n:
        return True
    return False


def is_substantive_commit_path(path: str) -> bool:
    cls = primary_commit_class(path)
    return cls in (PRODUCT_UI, "engine-backend", "harness-ci")


def reject_docs_state_only_staging(paths: list[str]) -> None:
    if not paths:
        return
    if not any(is_nightly_state_path(p) for p in paths):
        return
    if any(is_substantive_commit_path(p) for p in paths):
        return
    _die(f"{DOCS_STATE_ONLY_GATE_MSG}\n  Staged: {paths}")


DOCS_RULES_ONLY_GATE_MSG = (
    "clean-commit GATE: docs-rules-only commits are forbidden (owner directive).\n"
    "  Do not commit staged files that are only .cursor/rules, AGENT_CONTRACT.md, docs/*.md, "
    "or other docs-rules paths without product, engine, harness-ci, or test/CI changes.\n"
    "  Land docs-rules edits in the same commit as at least one substantive path "
    "(product-ui, engine-backend, or harness-ci — e.g. app/, tests/, frontend/src/, "
    ".github/workflows/, Dockerfile)."
)


def reject_docs_rules_only_staging(paths: list[str]) -> None:
    """Fail when staged paths are docs-rules only (no substantive code/CI/test paths)."""
    if not paths:
        return
    if any(is_substantive_commit_path(p) for p in paths):
        return
    non_carry = [p for p in paths if not is_state_carry_along_path(p)]
    if not non_carry:
        return
    if all(primary_commit_class(p) == "docs-rules" for p in non_carry):
        _die(f"{DOCS_RULES_ONLY_GATE_MSG}\n  Staged: {paths}")


def staged_commit_classes(paths: list[str]) -> dict[str, list[str]]:
    """Group staged paths by commit class.

    When any substantive path is staged, ``docs-rules`` paths (GDD, CONTENT, cursor
    rules) ride along without forcing a second class — same idea as STATE carry-along.
    Standalone docs-rules remains blocked by ``reject_docs_rules_only_staging``.
    """
    by_class: dict[str, list[str]] = {}
    has_substantive = any(is_substantive_commit_path(p) for p in paths)
    for path in paths:
        if is_state_carry_along_path(path):
            continue
        cls = primary_commit_class(path)
        if has_substantive and cls == "docs-rules":
            continue
        by_class.setdefault(cls, []).append(path)
    return by_class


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


def run_backend_surface_checks() -> list[str]:
    errors = verify_alembic_revision_uniqueness()
    errors.extend(verify_api_monkeypatch_mock_signatures())
    return errors


OPEN_INTENT_ENGINE_PATH = REPO / "app" / "director" / "open_intent_engine.py"
OPEN_INTENT_HOOK_GLOB = "*_open_intent.py"


def _open_intent_allowlist_from_source() -> frozenset[str]:
    if not OPEN_INTENT_ENGINE_PATH.is_file():
        raise ValueError(f"missing {OPEN_INTENT_ENGINE_PATH.relative_to(REPO)}")
    src = OPEN_INTENT_ENGINE_PATH.read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == "OPEN_INTENT_HOOK_ALLOWLIST":
                val = node.value
                if (
                    isinstance(val, ast.Call)
                    and isinstance(val.func, ast.Name)
                    and val.func.id == "frozenset"
                    and val.args
                    and isinstance(val.args[0], ast.Set)
                ):
                    return frozenset(ast.literal_eval(val.args[0]))
    raise ValueError("OPEN_INTENT_HOOK_ALLOWLIST frozenset({...}) not found in open_intent_engine.py")


def verify_open_intent_hook_allowlist() -> list[str]:
    """Ensure app/director/*_open_intent.py matches OPEN_INTENT_HOOK_ALLOWLIST."""
    try:
        allow = _open_intent_allowlist_from_source()
    except ValueError as exc:
        return [str(exc)]
    director = REPO / "app" / "director"
    on_disk = {p.name for p in director.glob(OPEN_INTENT_HOOK_GLOB) if p.is_file()}
    errors: list[str] = []
    for name in sorted(on_disk - set(allow)):
        errors.append(
            f"undocumented hook {name}: add to OPEN_INTENT_HOOK_ALLOWLIST "
            "in app/director/open_intent_engine.py and register in open_intent.py"
        )
    for name in sorted(set(allow) - on_disk):
        errors.append(f"allowlist entry {name} has no matching file under app/director/")
    return errors


def cmd_open_intent_architecture(_: argparse.Namespace) -> int:
    errors = verify_open_intent_hook_allowlist()
    if errors:
        _die(
            "open-intent-architecture GATE (owner directive — no parser proliferation):\n"
            + "\n".join(f"  - {e}" for e in errors)
            + "\n  See docs/agent-skills/open-intent-architecture.md"
        )
    return 0


def cmd_backend_surface(ns: argparse.Namespace) -> int:
    ci_mode = bool(getattr(ns, "ci", False))
    if not ci_mode:
        paths = staged_paths()
        if not stages_backend_surface(paths):
            return 0
    errors = run_backend_surface_checks()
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


def _load_queue_dod_contracts() -> dict:
    if not QUEUE_DOD_CONTRACTS_PATH.is_file():
        _die(f"queue-dod GATE: missing {QUEUE_DOD_CONTRACTS_PATH}")
    try:
        payload = json.loads(QUEUE_DOD_CONTRACTS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"queue-dod GATE: unreadable contracts: {exc}")
    items = payload.get("items") or {}
    missing = [i for i in QUEUE_DOD_ITEM_IDS if i not in items]
    if missing:
        _die(f"queue-dod GATE: contracts missing items: {missing}")
    for item_id in QUEUE_DOD_ITEM_IDS:
        for field in ("done_one_liner", "touch_paths", "ci_gate", "out_of_scope"):
            if field not in items[item_id]:
                _die(f"queue-dod GATE: item {item_id} missing field {field!r}")
    return payload


def queue_dod_contracts_digest() -> str:
    data = QUEUE_DOD_CONTRACTS_PATH.read_bytes()
    return hashlib.sha256(data).hexdigest()[:16]


def _path_matches_touch_pattern(path: str, pattern: str) -> bool:
    n = _normalized(path)
    pat = _normalized(pattern)
    if pat.endswith("/**"):
        return n.startswith(pat[:-3])
    if "*" in pat:
        return fnmatch.fnmatch(n, pat)
    return n == pat or n.startswith(pat if pat.endswith("/") else pat + "/")


def matched_queue_dod_items(staged: list[str]) -> set[str]:
    payload = _load_queue_dod_contracts()
    items = payload["items"]
    hit: set[str] = set()
    for path in staged:
        if _normalized(path) in DOD_META_PATHS:
            continue
        for item_id in QUEUE_DOD_ITEM_IDS:
            for pattern in items[item_id]["touch_paths"]:
                if _path_matches_touch_pattern(path, pattern):
                    hit.add(item_id)
                    break
    return hit


def is_product_implementation_path(path: str) -> bool:
    n = _normalized(path)
    return any(n.startswith(prefix) for prefix in PRODUCT_IMPLEMENTATION_PREFIXES)


def is_srd_import_layer_path(path: str) -> bool:
    n = _normalized(path)
    if n in SRD_IMPORT_LAYER_EXACT:
        return True
    return any(n.startswith(prefix) for prefix in SRD_IMPORT_LAYER_PREFIXES)


def is_queue_dod_meta_commit(staged: list[str]) -> bool:
    if not staged:
        return False
    for path in staged:
        n = _normalized(path)
        if n in DOD_META_PATHS:
            continue
        if n.startswith(".cursor/rules/") and "definition-of-done" in n:
            continue
        return False
    return True


def _load_quality_gate_16() -> dict:
    if not QUALITY_GATE_16_PATH.is_file():
        _die(f"quality-gate-16 GATE: missing {QUALITY_GATE_16_PATH}")
    try:
        payload = json.loads(QUALITY_GATE_16_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"quality-gate-16 GATE: unreadable registry: {exc}")
    for key in ("schema_version", "status", "primary_spine"):
        if key not in payload:
            _die(f"quality-gate-16 GATE: registry missing field {key!r}")
    spine = payload["primary_spine"]
    for key in ("spec_path", "harness_suite", "harness_dedicated_key"):
        if key not in spine:
            _die(f"quality-gate-16 GATE: primary_spine missing {key!r}")
    return payload


def quality_gate_16_done() -> bool:
    if not QUALITY_GATE_16_PATH.is_file():
        return False
    try:
        payload = json.loads(QUALITY_GATE_16_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    return payload.get("status") == "DONE"


def cmd_quality_gate_16_contracts(_: argparse.Namespace) -> int:
    payload = _load_quality_gate_16()
    spec = payload["primary_spine"]["spec_path"]
    if not (REPO / spec).is_file():
        _die(f"quality-gate-16 GATE: spine spec missing on disk: {spec}")
    print(
        f"quality-gate-16 registry OK (status={payload['status']}, spine={spec}, "
        f"blocks items {payload.get('blocks_queue_items', '17-30')})"
    )
    return 0


REQUIRED_FRIEND_BEAT_IDS = frozenset(
    {
        "primary_friend_spine",
        "alternate_friend_spine",
        "bandit_moral_fork",
        "captive_mercy_abandon",
        "bell_warden_to_caldus",
        "reload_persistence",
        "scene_first_play",
        "lite_free_tier",
    }
)


def _load_friend_player_beats() -> dict:
    if not FRIEND_PLAYER_BEATS_PATH.is_file():
        _die(f"friend-player-beats GATE: missing {FRIEND_PLAYER_BEATS_PATH}")
    try:
        payload = json.loads(FRIEND_PLAYER_BEATS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"friend-player-beats GATE: unreadable registry: {exc}")
    if payload.get("master_queue_item") != 17:
        _die("friend-player-beats GATE: master_queue_item must be 17")
    for beat_id in REQUIRED_FRIEND_BEAT_IDS:
        if not any(b.get("id") == beat_id for b in payload.get("beats") or []):
            _die(f"friend-player-beats GATE: missing beat {beat_id!r}")
    return payload


def cmd_friend_player_journey_beats_contracts(_: argparse.Namespace) -> int:
    payload = _load_friend_player_beats()
    missing: list[str] = []
    for beat in payload.get("beats") or []:
        for spec in beat.get("e2e_specs") or []:
            rel = spec.get("path")
            if rel and not (REPO / rel).is_file():
                missing.append(f"{beat['id']}: {rel}")
        for anchor in beat.get("pytest_anchors") or []:
            path_part = anchor.split("::", 1)[0]
            if not (REPO / path_part).is_file():
                missing.append(f"{beat['id']}: {anchor}")
    if missing:
        _die(
            "friend-player-beats GATE: proof paths missing on disk:\n"
            + "\n".join(f"  {line}" for line in missing)
        )
    gate16 = _load_quality_gate_16()
    spine = gate16["primary_spine"]["spec_path"]
    primary = next(b for b in payload["beats"] if b["id"] == "primary_friend_spine")
    paths = {s["path"] for s in primary.get("e2e_specs") or []}
    if spine not in paths:
        _die(f"friend-player-beats GATE: primary spine must include gate-16 spec {spine}")
    print(
        f"friend-player-beats registry OK (status={payload.get('status')}, "
        f"beats={len(payload.get('beats') or [])})"
    )
    return 0


def _proof_path_exists(rel: str) -> bool:
    path_part = rel.split("::", 1)[0]
    return (REPO / path_part).is_file()


def cmd_friend_player_assertion_intent_audit(_: argparse.Namespace) -> int:
    registry = _load_friend_player_beats()
    registry_ids = {b["id"] for b in registry.get("beats") or []}
    if not FRIEND_PLAYER_ASSERTION_INTENT_PATH.is_file():
        _die(f"assertion-intent GATE: missing {FRIEND_PLAYER_ASSERTION_INTENT_PATH}")
    try:
        audit = json.loads(FRIEND_PLAYER_ASSERTION_INTENT_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"assertion-intent GATE: unreadable audit: {exc}")
    if audit.get("master_queue_item") != 18:
        _die("assertion-intent GATE: master_queue_item must be 18")
    audit_beats = audit.get("beats") or []
    audit_ids = {b.get("beat_id") for b in audit_beats}
    if audit_ids != registry_ids:
        missing = registry_ids - audit_ids
        extra = audit_ids - registry_ids
        _die(
            "assertion-intent GATE: beat ids must match item-17 registry.\n"
            f"  missing: {sorted(missing)}\n"
            f"  extra: {sorted(extra)}"
        )
    missing_proofs: list[str] = []
    for entry in audit_beats:
        proofs = entry.get("machine_proofs") or []
        if not proofs:
            missing_proofs.append(f"{entry.get('beat_id')}: no machine_proofs")
            continue
        for rel in proofs:
            if not _proof_path_exists(rel):
                missing_proofs.append(f"{entry.get('beat_id')}: {rel}")
    tightened = audit.get("tightened_assertions") or []
    if len(tightened) < 1:
        _die("assertion-intent GATE: need >=1 tightened_assertions entry")
    for item in tightened:
        rel = item.get("path")
        if not rel or not _proof_path_exists(rel):
            missing_proofs.append(f"tightened: {rel}")
    if missing_proofs:
        _die(
            "assertion-intent GATE: proof paths missing on disk:\n"
            + "\n".join(f"  {line}" for line in missing_proofs)
        )
    print(
        f"assertion-intent audit OK (status={audit.get('status')}, "
        f"beats={len(audit_beats)}, tightened={len(tightened)})"
    )
    return 0


def _path_on_disk(rel: str) -> bool:
    path = REPO / rel.rstrip("/")
    if rel.endswith("/"):
        return path.is_dir()
    return path.is_file()


def cmd_friend_player_scene_first_ux_contract(_: argparse.Namespace) -> int:
    if not FRIEND_PLAYER_SCENE_FIRST_UX_PATH.is_file():
        _die(f"scene-first-ux GATE: missing {FRIEND_PLAYER_SCENE_FIRST_UX_PATH}")
    try:
        payload = json.loads(FRIEND_PLAYER_SCENE_FIRST_UX_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"scene-first-ux GATE: unreadable contract: {exc}")
    if payload.get("master_queue_item") != 20:
        _die("scene-first-ux GATE: master_queue_item must be 20")
    regions = payload.get("shell_regions") or []
    required_region_ids = {"orient", "stakes", "affordance", "quiet_nav"}
    found = {r.get("id") for r in regions}
    if not required_region_ids.issubset(found):
        _die(f"scene-first-ux GATE: shell_regions must include {sorted(required_region_ids)}")
    downstream = payload.get("downstream_acceptance") or []
    downstream_items = {int(d.get("item")) for d in downstream if d.get("item") is not None}
    if downstream_items != {21, 22, 23, 24}:
        _die("scene-first-ux GATE: downstream_acceptance must cover items 21–24 exactly")
    missing: list[str] = []
    for rel in payload.get("machine_proofs") or []:
        if not _path_on_disk(rel):
            missing.append(f"machine_proofs: {rel}")
    for crit in payload.get("resume_criteria") or []:
        for rel in crit.get("machine_proofs") or []:
            if not _path_on_disk(rel):
                missing.append(f"{crit.get('id')}: {rel}")
    for shot in payload.get("screenshot_evidence") or []:
        rel = shot.get("path")
        if rel and not _path_on_disk(rel):
            missing.append(f"screenshot: {rel}")
    if missing:
        _die(
            "scene-first-ux GATE: proof paths missing on disk:\n"
            + "\n".join(f"  {line}" for line in missing)
        )
    state = (REPO / "docs" / "NIGHTLY_DEVELOPMENT_STATE.md").read_text(encoding="utf-8")
    if payload.get("status") == "DONE" and "### Scene-first UX build contract (master **20**" not in state:
        _die(
            "scene-first-ux GATE: STATE must contain "
            "§ Scene-first UX build contract (master **20**) when status DONE"
        )
    print(
        f"scene-first-ux contract OK (status={payload.get('status')}, "
        f"regions={len(regions)}, downstream={len(downstream)})"
    )
    return 0


def cmd_friend_player_location_plates_inventory(_: argparse.Namespace) -> int:
    if not FRIEND_PLAYER_LOCATION_PLATES_PATH.is_file():
        _die(f"location-plates GATE: missing {FRIEND_PLAYER_LOCATION_PLATES_PATH}")
    try:
        payload = json.loads(FRIEND_PLAYER_LOCATION_PLATES_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"location-plates GATE: unreadable registry: {exc}")
    if payload.get("master_queue_item") != 24:
        _die("location-plates GATE: master_queue_item must be 24")
    locations = payload.get("locations") or []
    if len(locations) != 9:
        _die(f"location-plates GATE: expected 9 friend-path locations, got {len(locations)}")
    paths = []
    public_root = REPO / "frontend" / "public"
    for row in locations:
        asset = row.get("orient_asset") or {}
        rel = str(asset.get("public_path") or "").lstrip("/")
        if not rel:
            _die(f"location-plates GATE: missing public_path for {row.get('canonical_name_en')!r}")
        disk = public_root / rel
        if not disk.is_file():
            _die(f"location-plates GATE: plate file missing on disk: {rel}")
        paths.append(asset.get("public_path"))
    if len(set(paths)) != 9:
        _die("location-plates GATE: plate public_path values must be unique")
    for rel in payload.get("machine_proofs") or []:
        if not _path_on_disk(rel):
            _die(f"location-plates GATE: machine_proofs missing: {rel}")
    print(
        f"location-plates inventory OK (status={payload.get('status')}, locations={len(locations)})"
    )
    return 0


def cmd_cpe_scene_first_play_item23_evidence(_: argparse.Namespace) -> int:
    if not CPE_ITEM_23_SCENE_FIRST_PLAY_PATH.is_file():
        _die(f"item-23 GATE: missing {CPE_ITEM_23_SCENE_FIRST_PLAY_PATH}")
    try:
        payload = json.loads(CPE_ITEM_23_SCENE_FIRST_PLAY_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"item-23 GATE: unreadable registry: {exc}")
    if payload.get("master_queue_item") != 23:
        _die("item-23 GATE: master_queue_item must be 23")
    if payload.get("width_gate_px") != [320, 430]:
        _die("item-23 GATE: width_gate_px must be [320, 430]")
    missing: list[str] = []
    for shot in payload.get("screenshot_evidence") or []:
        rel = shot.get("path")
        if rel and not _path_on_disk(rel):
            missing.append(f"screenshot: {rel}")
    for rel in payload.get("machine_proofs") or []:
        if not _path_on_disk(rel):
            missing.append(f"machine_proofs: {rel}")
    if missing:
        _die(
            "item-23 GATE: proof paths missing on disk:\n"
            + "\n".join(f"  {line}" for line in missing)
        )
    print(f"item-23 scene-first Play evidence OK (status={payload.get('status')})")
    return 0


def cmd_queue_dod_contracts(_: argparse.Namespace) -> int:
    _load_queue_dod_contracts()
    print(f"queue-dod contracts OK ({len(QUEUE_DOD_ITEM_IDS)} items, digest {queue_dod_contracts_digest()})")
    return 0


def cmd_dod_stamp(ns: argparse.Namespace) -> int:
    items = [str(i) for i in ns.items]
    for item_id in items:
        if item_id not in QUEUE_DOD_ITEM_IDS:
            _die(f"dod-stamp: item {item_id!r} not in Friends queue range 17–30")
    DOD_STAMP_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "queue_items": sorted(items),
        "contracts_digest": queue_dod_contracts_digest(),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    DOD_STAMP_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"dod stamp written: {DOD_STAMP_PATH} items={items}")
    return 0


def cmd_queue_dod_require(_: argparse.Namespace) -> int:
    staged = staged_paths()
    if not staged or is_queue_dod_meta_commit(staged):
        return 0
    product_paths = [p for p in staged if is_product_implementation_path(p)]
    product_paths = [p for p in product_paths if primary_commit_class(p) != "harness-ci"]
    product_paths = [p for p in product_paths if not is_srd_import_layer_path(p)]
    if not product_paths:
        return 0
    matched = matched_queue_dod_items(product_paths)
    if not matched:
        return 0
    if not quality_gate_16_done():
        _die(
            "queue-dod GATE (items 17–30): master item 16 / quality-gate-16 not DONE.\n"
            f"  Complete § Produktová fronta #5 and set status DONE in {QUALITY_GATE_16_PATH.name}.\n"
            f"  Matched queue items on this commit: {sorted(matched)}"
        )
    if not DOD_STAMP_PATH.is_file():
        _die(
            "queue-dod GATE (items 17–30): product-path commit without dod-commit stamp.\n"
            f"  Product paths: {product_paths}\n"
            f"  Matched queue items: {sorted(matched)}\n"
            f"  Post DoD contract in chat, then:\n"
            f"    python tools/agent_gates.py dod-stamp --items {' '.join(sorted(matched))}"
        )
    try:
        stamp = json.loads(DOD_STAMP_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(f"queue-dod GATE: dod stamp unreadable: {exc}")
    if stamp.get("contracts_digest") != queue_dod_contracts_digest():
        _die(
            "queue-dod GATE: dod stamp digest stale — re-run dod-stamp after reading "
            f"{QUEUE_DOD_CONTRACTS_PATH}"
        )
    stamped_items = set(stamp.get("queue_items") or [])
    if not matched <= stamped_items:
        _die(
            "queue-dod GATE: stamp does not cover matched items.\n"
            f"  Matched: {sorted(matched)}\n"
            f"  Stamped: {sorted(stamped_items)}"
        )
    return 0


def cmd_clean_commit(ns: argparse.Namespace) -> int:
    paths = staged_paths()
    if not paths:
        return 0
    reject_docs_state_only_staging(paths)
    reject_docs_rules_only_staging(paths)
    by_class = staged_commit_classes(paths)
    if not by_class:
        _die(f"{DOCS_STATE_ONLY_GATE_MSG}\n  Staged: {paths}")
    if len(by_class) > 1:
        _die(
            "clean-commit GATE: one commit class per commit (docs/agent-skills/clean-commits.md).\n"
            + "\n".join(f"  {k}: {v}" for k, v in sorted(by_class.items()))
        )
    code = cmd_queue_dod_require(ns)
    if code != 0:
        return code
    return cmd_backend_surface(ns)


def _origin_tip_sha() -> str | None:
    proc = _run(["git", "rev-parse", f"origin/{BRANCH}"])
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


CI_WORKFLOW_FILE = "ci.yml"
CI_VERIFY_ANCHOR_JOB = "backend"
GITHUB_ACTIONS_API = "https://api.github.com/repos/RadaCz/DoupeDraka/actions"
# Persisted full ci.yml matrix green for docs-only tip autoadvance (see ci_autoadvance_matrix_verification).
LAST_FULL_MATRIX_GREEN_PATH = REPO / ".agent" / "last_full_matrix_green.json"
# Owner seed (Texera): merged verify matrix in ci.yml before docs-only STATE tip chain.
SEED_FULL_MATRIX_GREEN_SHA = "3b0babc70233f0611b8181b32b9cb265acbb0317"
SEED_FULL_MATRIX_GREEN_RUN_ID = 48969794715


def _github_actions_json(path: str) -> dict | list | None:
    import urllib.error
    import urllib.request

    url = path if path.startswith("http") else f"{GITHUB_ACTIONS_API}/{path.lstrip('/')}"
    try:
        with urllib.request.urlopen(url, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError, OSError):
        return None


def _sha_matches_run(head_sha: str, run_head: str) -> bool:
    head_sha = head_sha.strip().lower()
    run_head = (run_head or "").strip().lower()
    return bool(run_head) and (run_head == head_sha or run_head.startswith(head_sha[:12]))


def _latest_ci_run_for_sha(head_sha: str) -> dict | None:
    proc = gh_with_env.run_gh(
        [
            "run",
            "list",
            f"--workflow={CI_WORKFLOW_FILE}",
            f"--branch={BRANCH}",
            "-L",
            "8",
            "--json",
            "databaseId,headSha,status,conclusion",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode == 0:
        try:
            runs = json.loads(proc.stdout)
        except json.JSONDecodeError:
            runs = []
        for run in runs:
            if _sha_matches_run(head_sha, run.get("headSha", "")):
                return run
    payload = _github_actions_json(f"runs?branch={BRANCH}&per_page=15")
    if not isinstance(payload, dict):
        return None
    for run in payload.get("workflow_runs", []):
        path = run.get("path") or ""
        if not path.endswith(CI_WORKFLOW_FILE):
            continue
        if _sha_matches_run(head_sha, run.get("head_sha", "")):
            return {
                "databaseId": run.get("id"),
                "headSha": run.get("head_sha"),
                "status": run.get("status"),
                "conclusion": run.get("conclusion"),
            }
    return None


def _ci_jobs_for_run(run_id: int) -> list[dict]:
    proc = gh_with_env.run_gh(
        ["run", "view", str(run_id), "--json", "jobs"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode == 0:
        try:
            data = json.loads(proc.stdout)
            jobs = data.get("jobs")
            if isinstance(jobs, list):
                return jobs
        except json.JSONDecodeError:
            pass
    payload = _github_actions_json(f"runs/{run_id}/jobs?per_page=50")
    if isinstance(payload, dict):
        jobs = payload.get("jobs")
        if isinstance(jobs, list):
            return jobs
    return []


def _git_is_ancestor(ancestor: str, descendant: str) -> bool:
    ancestor = (ancestor or "").strip()
    descendant = (descendant or "").strip()
    if not ancestor or not descendant:
        return False
    proc = _run(["git", "merge-base", "--is-ancestor", ancestor, descendant])
    return proc.returncode == 0


def load_last_full_matrix_green() -> dict | None:
    """Last tip where ci.yml heavy matrix (backend job) completed success."""
    if not LAST_FULL_MATRIX_GREEN_PATH.is_file():
        return None
    try:
        doc = json.loads(LAST_FULL_MATRIX_GREEN_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    return doc if isinstance(doc, dict) and doc.get("sha") else None


def save_last_full_matrix_green(doc: dict) -> None:
    LAST_FULL_MATRIX_GREEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    LAST_FULL_MATRIX_GREEN_PATH.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def ensure_last_full_matrix_green_record() -> dict | None:
    """Return on-disk record or seed when seed SHA is ancestor of origin tip."""
    doc = load_last_full_matrix_green()
    if doc:
        return doc
    tip = _origin_tip_sha() or _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    if tip and _git_is_ancestor(SEED_FULL_MATRIX_GREEN_SHA, tip):
        doc = {
            "sha": SEED_FULL_MATRIX_GREEN_SHA,
            "run_id": SEED_FULL_MATRIX_GREEN_RUN_ID,
            "branch": BRANCH,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "source": "owner_seed_texera",
            "matrix_verified": True,
            "note": "Full ci.yml matrix; docs-only tips reuse as verification basis when ancestor.",
        }
        save_last_full_matrix_green(doc)
        return doc
    return None


def _persist_full_matrix_green(head_sha: str, run_id: int | None = None) -> None:
    head_sha = head_sha.strip()
    existing = load_last_full_matrix_green()
    if existing and existing.get("sha") == head_sha:
        return
    save_last_full_matrix_green(
        {
            "sha": head_sha,
            "run_id": run_id,
            "branch": BRANCH,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "source": "ci_verify_matrix",
            "matrix_verified": True,
        }
    )


def ci_autoadvance_matrix_verification(head_sha: str) -> tuple[bool | None, str, str | None]:
    """Autoadvance CI verification: tip matrix or docs-only + ancestor full-matrix basis.

    Returns (ok, reason, basis_sha). ok=None when CI/matrix unreadable or in progress.
    basis_sha is the full-matrix green commit used when tip CI is docs-only success.
    """
    matrix = _ci_verify_matrix_executed(head_sha)
    if matrix is True:
        run = _latest_ci_run_for_sha(head_sha)
        run_id = run.get("databaseId") if run else None
        _persist_full_matrix_green(head_sha, int(run_id) if run_id is not None else None)
        return True, "tip_full_matrix", head_sha
    if matrix is None:
        return None, "tip_matrix_unverified", None

    basis_doc = ensure_last_full_matrix_green_record()
    if not basis_doc:
        return False, "docs_only_no_basis_record", None
    basis_sha = str(basis_doc["sha"])
    if not _git_is_ancestor(basis_sha, head_sha):
        return False, "basis_not_ancestor_of_tip", basis_sha

    if basis_doc.get("matrix_verified") and basis_doc.get("source") == "owner_seed_texera":
        basis_matrix = _ci_verify_matrix_executed(basis_sha)
        if basis_matrix is False:
            return False, "seed_basis_matrix_recheck_failed", basis_sha
        if basis_matrix is None:
            return True, "docs_only_ancestor_seed_trusted", basis_sha
        return True, "docs_only_ancestor_seed", basis_sha

    basis_matrix = _ci_verify_matrix_executed(basis_sha)
    if basis_matrix is True:
        return True, "docs_only_ancestor", basis_sha
    if basis_matrix is None:
        return None, "basis_matrix_unverified", basis_sha
    return False, "basis_not_full_matrix", basis_sha


def _ci_verify_matrix_executed(head_sha: str) -> bool | None:
    """True when ci.yml heavy matrix ran (backend job success, not docs_only skip)."""
    run = _latest_ci_run_for_sha(head_sha)
    if not run:
        return None
    run_id = run.get("databaseId")
    status = run.get("status")
    conclusion = run.get("conclusion")
    if status != "completed":
        return None
    if conclusion != "success":
        return False
    if run_id is None:
        return None
    jobs = _ci_jobs_for_run(int(run_id))
    if not jobs:
        return None
    by_name = {j.get("name"): j for j in jobs if j.get("name")}
    anchor = by_name.get(CI_VERIFY_ANCHOR_JOB)
    if not anchor:
        return False
    if anchor.get("conclusion") == "success":
        return True
    if anchor.get("conclusion") == "skipped":
        return False
    return False


def _latest_ci_conclusion(head_sha: str) -> str | None:
    proc = gh_with_env.run_gh(
        [
            "run", "list",
            f"--workflow={CI_WORKFLOW_FILE}",
            f"--branch={BRANCH}",
            "-L", "5",
            "--json", "conclusion,headSha,status",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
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
    if conclusion == "success":
        return 0
    if conclusion == "in_progress":
        print(f"stability-gate: CI is in progress on {tip[:8]}…; continuing per AUTONOMIE.")
        return 0
    if _is_repair_only(paths):
        return 0
    if not paths:
        return 0

    # AUTONOMIE stops unrelated product work only for a known failed run on the
    # current origin tip. An unavailable query, absent run, or cancellation is
    # unverified—not a failure—and must not become an extra pause condition.
    if conclusion is None:
        print(
            f"stability-gate: CI status unavailable for {tip[:8]}…; "
            "continuing per AUTONOMIE without claiming green."
        )
        return 0
    if conclusion in ("unknown", "cancelled", "skipped", "neutral"):
        baseline = ensure_last_full_matrix_green_record()
        baseline_sha = baseline.get("sha") if baseline else None
        if baseline_sha and _git_is_ancestor(str(baseline_sha), tip):
            print(
                f"stability-gate: current CI is {conclusion} on {tip[:8]}…; continuing from verified "
                f"green ancestor {str(baseline_sha)[:8]}… per AUTONOMIE."
            )
            return 0
        print(
            f"stability-gate: CI conclusion={conclusion} on {tip[:8]}…; "
            "continuing per AUTONOMIE without claiming green."
        )
        return 0
    if conclusion not in ("failure", "timed_out", "action_required", "startup_failure"):
        print(
            f"stability-gate: CI conclusion={conclusion!r} on {tip[:8]}… is not a known failure; "
            "continuing without claiming green."
        )
        return 0
    _die(
        "stability-gate BLOCK: CI run failed or requires action on the origin tip "
        f"({tip[:8]}…, conclusion={conclusion or 'unavailable'}).\n"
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


def _current_branch() -> str | None:
    proc = _run(["git", "rev-parse", "--abbrev-ref", "HEAD"])
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def cmd_docs_buffer_local(_: argparse.Namespace) -> int:
    branch = _current_branch()
    if branch != BRANCH:
        return 0
    remote_tip = _origin_tip_sha()
    if not remote_tip:
        return 0
    head = _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    err = check_docs_buffer_push_gate(ref=NIGHTLY_REF, before=remote_tip, after=head)
    if err:
        _die(err)
    return 0


def cmd_docs_buffer_ci(ns: argparse.Namespace) -> int:
    err = check_docs_buffer_push_gate(
        ref=NIGHTLY_REF,
        before=ns.before,
        after=ns.after,
    )
    if err:
        _die(err)
    return 0


def _unpushed_frontend_src_touched() -> bool:
    """True when commits ahead of origin/{BRANCH} may include frontend TypeScript."""
    tip = _origin_tip_sha()
    if not tip:
        return True
    head = _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    if tip == head:
        return False
    names = _run(["git", "diff", "--name-only", f"{tip}..HEAD"])
    if names.returncode != 0:
        return True
    prefixes = ("frontend/src/", "frontend/e2e/")
    return any(
        line.startswith(prefixes)
        for line in names.stdout.splitlines()
        if line.strip()
    )


def _run_frontend_tsc(*, project: str | None = None) -> int:
    frontend = REPO / "frontend"
    tsc_bin = frontend / "node_modules" / "typescript" / "bin" / "tsc"
    if not tsc_bin.is_file():
        _die(
            "post-action-verification GATE: frontend/typescript missing.\n"
            "  Run: cd frontend && npm ci"
        )
    node = os.environ.get("NODE", "node")
    cmd = [node, str(tsc_bin), "--noEmit"]
    if project:
        cmd.extend(["-p", project])
    return subprocess.run(cmd, cwd=frontend, check=False).returncode


def _frontend_typecheck_before_push() -> int:
    if not _unpushed_frontend_src_touched():
        return 0
    if _run_frontend_tsc() != 0:
        _die(
            "post-action-verification GATE: frontend typecheck failed on unpushed commits.\n"
            "  Run: cd frontend && npx tsc --noEmit\n"
            "  Fix TypeScript errors before push (matches CI frontend job)."
        )
    if _run_frontend_tsc(project="e2e/tsconfig.json") != 0:
        _die(
            "post-action-verification GATE: frontend e2e typecheck failed on unpushed commits.\n"
            "  Run: cd frontend && npm run typecheck:e2e\n"
            "  Fix TypeScript errors before push (matches CI frontend job)."
        )
    return 0


def cmd_cost_push(ns: argparse.Namespace) -> int:
    code = cmd_docs_buffer_local(ns)
    if code != 0:
        return code
    code = _frontend_typecheck_before_push()
    if code != 0:
        return code
    if not LOCAL_REPRO_PATH.is_file():
        return 0
    try:
        repro = json.loads(LOCAL_REPRO_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        _die(
            "cost-awareness GATE: push blocked — local reproduction marker is unreadable.\n"
            f"  Inspect {LOCAL_REPRO_PATH}, run the recorded reproducer after fixing it, "
            "then remove the marker.\n"
            f"  Details: {exc}"
        )
    failure_class = repro.get("failure_class") if isinstance(repro, dict) else None
    command = repro.get("command") if isinstance(repro, dict) else None
    if not failure_class or not command:
        _die(
            "cost-awareness GATE: push blocked — local reproduction marker is incomplete.\n"
            f"  Inspect {LOCAL_REPRO_PATH}, verify the fix with the reproducer, then remove the marker."
        )
    _die(
        "cost-awareness GATE: push blocked — a locally reproduced failure is still marked "
        f"({failure_class}). A new HEAD or empty staging area does not prove it is fixed.\n"
        f"  Run the recorded reproducer successfully, then remove {LOCAL_REPRO_PATH}.\n"
        f"  Repro command: {command}"
    )
    return 0


def cmd_pre_commit(_: argparse.Namespace) -> int:
    """Validate the commit itself; integration checks belong to pre-push."""
    code = cmd_open_intent_architecture(_)
    if code != 0:
        return code
    return cmd_clean_commit(_)


def cmd_coordinator_task_validate(ns: argparse.Namespace) -> int:
    """Delegate to tools/validate_coordinator_task.py (stdin / file passthrough)."""
    script = REPO / "tools" / "validate_coordinator_task.py"
    argv = [sys.executable, str(script)]
    if ns.stdin or ns.path is None:
        argv.append("--stdin")
        return subprocess.call(argv)
    argv.append(ns.path)
    return subprocess.call(argv)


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

    p_docs_ci = sub.add_parser(
        "docs-buffer-ci",
        help="CI: block STATE branch-tip-only docs pushes on agent/nightly-development",
    )
    p_docs_ci.add_argument("--before", required=True)
    p_docs_ci.add_argument("--after", required=True)
    sub.add_parser(
        "docs-buffer-local",
        help="Local: block STATE branch-tip-only changes ahead of origin",
    )
    sub.add_parser("cost-push", help="docs policy + block push while a local repro is unresolved")
    sub.add_parser("pre-commit", help="Hook entry: validate commit contents and class")
    p_coord = sub.add_parser(
        "coordinator-task-validate",
        help="Validate CallDynamicTool Task JSON before parent spawn (see task-spawn-require-prompt.mdc)",
    )
    p_coord.add_argument("path", nargs="?", help='JSON file or omit with --stdin')
    p_coord.add_argument("--stdin", action="store_true", help="Read JSON from stdin")
    sub.add_parser(
        "open-intent-architecture",
        help="Block new app/director/*_open_intent.py without allowlist update",
    )
    p_backend_surface = sub.add_parser(
        "backend-surface",
        help="Alembic uniqueness + API mock signatures when alembic/db/api staged",
    )
    p_backend_surface.add_argument(
        "--ci",
        action="store_true",
        help="Always run checks (CI / full tree — no git stage dependency)",
    )
    sub.add_parser("queue-dod-contracts", help="Validate items 17-30 DoD contract registry")
    sub.add_parser(
        "quality-gate-16-contracts",
        help="Validate item-16 spine registry (blocks queue-dod until DONE)",
    )
    sub.add_parser(
        "friend-player-journey-beats-contracts",
        help="Validate master queue item 17 friend journey beat registry",
    )
    sub.add_parser(
        "friend-player-assertion-intent-audit",
        help="Validate master queue item 18 assertion-intent audit registry",
    )
    sub.add_parser(
        "friend-player-scene-first-ux-contract",
        help="Validate master queue item 20 scene-first UX build contract",
    )
    sub.add_parser(
        "friend-player-location-plates-inventory",
        help="Validate master queue item 24 friend-path location plates inventory",
    )
    sub.add_parser(
        "cpe-scene-first-play-item23-evidence",
        help="Validate master queue item 23 scene-first Play UI evidence registry",
    )
    p_dod = sub.add_parser("dod-stamp", help="Stamp active queue items after DoD contract posted")
    p_dod.add_argument("--items", nargs="+", required=True)

    ns = parser.parse_args()
    handlers = {
        "clean-commit": cmd_clean_commit,
        "open-intent-architecture": cmd_open_intent_architecture,
        "backend-surface": cmd_backend_surface,
        "queue-dod-contracts": cmd_queue_dod_contracts,
        "quality-gate-16-contracts": cmd_quality_gate_16_contracts,
        "friend-player-journey-beats-contracts": cmd_friend_player_journey_beats_contracts,
        "friend-player-assertion-intent-audit": cmd_friend_player_assertion_intent_audit,
        "friend-player-scene-first-ux-contract": cmd_friend_player_scene_first_ux_contract,
        "friend-player-location-plates-inventory": cmd_friend_player_location_plates_inventory,
        "cpe-scene-first-play-item23-evidence": cmd_cpe_scene_first_play_item23_evidence,
        "dod-stamp": cmd_dod_stamp,
        "stability-gate": cmd_stability_gate,
        "reflection-require": cmd_reflection_require,
        "reflection-stamp": cmd_reflection_stamp,
        "local-repro-mark": cmd_local_repro_mark,
        "docs-buffer-ci": cmd_docs_buffer_ci,
        "docs-buffer-local": cmd_docs_buffer_local,
        "cost-push": cmd_cost_push,
        "pre-commit": cmd_pre_commit,
        "coordinator-task-validate": cmd_coordinator_task_validate,
    }
    return handlers[ns.cmd](ns)


if __name__ == "__main__":
    sys.exit(main())
