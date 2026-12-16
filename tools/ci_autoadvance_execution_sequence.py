#!/usr/bin/env python3
"""Prepare nightly-game-dev Task payload after green CI on agent/nightly-development.

Does not invoke CallDynamicTool — writes coordinator-task-payload.json and
.agent/ci_autoadvance_pending.json for an explicitly invoked local coordinator handoff.

Usage:
  python tools/ci_autoadvance_execution_sequence.py --head-sha <sha> \\
      --branch agent/nightly-development
  python tools/ci_autoadvance_execution_sequence.py --head-sha <sha> --dry-run

Exit codes:
  0 — payload validated; pending JSON written (ready to spawn)
  1 — error (validate failure, missing writer, parse error)
  2 — skip (sha mismatch, CI not success, stability gate, no SRD row, in progress)

Docs-only tip CI (contracts-only green) may autoadvance when ``.agent/last_full_matrix_green.json``
records a full-matrix-green SHA that is a git ancestor of the tip (seed: ``3b0babc`` run 48969794715).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_BRANCH = "agent/nightly-development"
EXECUTION_SEQUENCE = REPO / "docs" / "EXECUTION_SEQUENCE.md"
PAYLOAD_PATH = REPO / "coordinator-task-payload.json"
PENDING_PATH = REPO / ".agent" / "ci_autoadvance_pending.json"
VALIDATOR = REPO / "tools" / "validate_coordinator_task.py"


def _validator_module():
    spec = importlib.util.spec_from_file_location("validate_coordinator_task", VALIDATOR)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


# EXECUTION_SEQUENCE §2 table rows that are SRD import tranches (not closure row 10).
SRD_IMPORT_TABLE_ROWS = frozenset(range(5, 10))  # rows 5–9 → tranches 6–10

WRITER_SCRIPTS: dict[str, str] = {
    "equipment": "_write_coordinator_payload_srd_equipment.py",
    "monster": "_write_coordinator_payload_srd_monster.py",
    "class": "_write_coordinator_payload_srd_class.py",
    "race": "_write_coordinator_payload_srd_race.py",
}

TRANCHE_META: dict[int, tuple[str, int, str]] = {
    # table_row: (slug, srd_tranche_number, short_title)
    5: ("race", 6, "races"),
    6: ("skill", 7, "skills"),
    7: ("combat", 8, "combat"),
    8: ("spellcasting", 9, "spellcasting"),
    9: ("spell", 10, "spells"),
}


@dataclass(frozen=True)
class ExecutionRow:
    table_num: int
    title: str
    status_raw: str

    @property
    def is_hotovo(self) -> bool:
        return "HOTOVO" in self.status_raw.upper()

    @property
    def is_actionable(self) -> bool:
        upper = self.status_raw.upper()
        if self.is_hotovo:
            return False
        return "PAK" in upper or "TEĎ" in upper or "TED" in upper or "PENDING" in upper


TABLE_ROW_RE = re.compile(
    r"^\|\s*(\d+)\s*\|\s*\*\*SRD tranche\s+\d+\*\*[^|]*\|\s*[^|]+\|\s*[^|]+\|\s*(.+?)\s*\|\s*$"
)


def _load_agent_gates():
    spec = importlib.util.spec_from_file_location("agent_gates", REPO / "tools" / "agent_gates.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load agent_gates")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_execution_sequence_table(text: str) -> list[ExecutionRow]:
    rows: list[ExecutionRow] = []
    for line in text.splitlines():
        m = TABLE_ROW_RE.match(line.strip())
        if not m:
            continue
        num = int(m.group(1))
        if num not in SRD_IMPORT_TABLE_ROWS:
            continue
        status = m.group(2).strip()
        title_m = re.search(r"\*\*SRD tranche\s+(\d+)\*\*\s*—\s*([^|*]+)", line)
        title = title_m.group(2).strip() if title_m else f"row-{num}"
        rows.append(ExecutionRow(table_num=num, title=title, status_raw=status))
    return sorted(rows, key=lambda r: r.table_num)


def first_pending_srd_row(rows: list[ExecutionRow]) -> ExecutionRow | None:
    for row in rows:
        if row.is_hotovo:
            continue
        if row.is_actionable:
            return row
    return None


def _inline_task_arguments(slug: str, tranche: int, title: str) -> dict:
    return {
        "description": f"SRD {slug} tranche {tranche} layer",
        "prompt": _inline_prompt(slug, tranche, title),
        "subagent_type": "nightly-game-dev",
        "model": "composer-2.5",
    }


def _inline_payload(slug: str, tranche: int, title: str) -> dict:
    vct = _validator_module()
    return vct.make_call_dynamic_tool_envelope(_inline_task_arguments(slug, tranche, title))


def _inline_prompt(slug: str, tranche: int, title: str) -> str:
    templates = {
        "race": (
            f"## Owner directive — SRD layer: races ONLY (tranche {tranche})\n\n"
            f"**Repo:** `D:/DoupeDraka`\n"
            f"**Branch:** `{DEFAULT_BRANCH}`\n"
            "**Scope:** SRD import vertical — **races** (mirror classes tranche 5 / monsters tranche 4). "
            "**Do NOT** start MERGED item 6 Billing or unrelated queue rows.\n\n"
            "### Execution order (mandatory — same as classes / monsters)\n"
            "1. **SRD records from dataset first** — add/run `scripts/extract_srd51_race_layer.py`; "
            "land `data/srd/srd51_race_hooks.json` from pinned `5e-SRD-Races.json` + Chapter One MVP "
            "trait hooks. No engine consumer edits until the artifact exists.\n"
            "2. **Generated parity tests** — regenerate `tests/test_srd_race_layer.py`; "
            "`python -m pytest tests/test_srd_race_layer.py -q` exit **0**.\n"
            "3. **Engine code last** — extend `app/engine/srd_race_facts.py` (loader SOT) and minimal "
            "wiring only after (1)+(2) are green locally.\n\n"
            "### Gates\n"
            "`python tools/agent_gates.py stability-gate --working-tree` if origin tip CI red.\n"
            "MVP scope: **4/9** playable (`human`, `elf`, `dwarf`, `halfling`); mechanics in "
            "`race_features.py` — hooks JSON is metadata + Ch1 `trait_id` slots only.\n\n"
            "### Deliverables\n"
            "Extract script + artifact, `srd_race_facts.py`, ENGINE_EXTENSION_MAP + EXECUTION_SEQUENCE "
            "row HOTOVO, `validate_coordinator_task.py` exit **0**.\n"
        ),
        "skill": (
            f"## Owner directive — SRD layer: skills ONLY (tranche {tranche})\n\n"
            f"**Repo:** `D:/DoupeDraka`\n"
            f"**Branch:** `{DEFAULT_BRANCH}`\n"
            f"**Scope:** SRD import vertical — **skills** (mirror races tranche 6). "
            "**Do NOT** start Billing or unrelated EXECUTION_SEQUENCE rows.\n\n"
            "### Execution order\n"
            "1. **SRD records** — `scripts/extract_srd51_skill_layer.py` → "
            "`data/srd/srd51_skill_hooks.json` from pinned `5e-SRD-Skills.json` + Ch1 hooks.\n"
            "2. **Generated parity** — `tests/test_srd_skill_layer.py` green.\n"
            "3. **Engine last** — extend `app/engine/srd_skill_facts.py` after (1)+(2).\n\n"
            "### Gates\n"
            "`python tools/agent_gates.py stability-gate --working-tree` if origin tip CI red.\n\n"
            "### Deliverables\n"
            "Extract script + artifact, engine loader SOT, ENGINE_EXTENSION_MAP row, "
            "EXECUTION_SEQUENCE row HOTOVO + §4 pointer, validate coordinator payload exit 0.\n"
        ),
        "combat": (
            f"## Owner directive — SRD layer: combat ONLY (tranche {tranche})\n\n"
            f"**Repo:** `D:/DoupeDraka`\n"
            f"**Branch:** `{DEFAULT_BRANCH}`\n"
            "**Scope:** SRD combat pin — action economy, attacks, saves metadata (scoped Ch1).\n\n"
            "Same three-step pattern: dataset → generated pytest → `app/engine/srd_combat_facts.py`.\n"
        ),
        "spellcasting": (
            f"## Owner directive — SRD layer: spellcasting ONLY (tranche {tranche})\n\n"
            f"**Repo:** `D:/DoupeDraka`\n"
            f"**Branch:** `{DEFAULT_BRANCH}`\n"
            "**Scope:** Slots, preparation, concentration metadata (cast pipeline hooks).\n\n"
            "Same three-step pattern: dataset → generated pytest → engine loader last.\n"
        ),
        "spell": (
            f"## Owner directive — SRD layer: spells ONLY (tranche {tranche})\n\n"
            f"**Repo:** `D:/DoupeDraka`\n"
            f"**Branch:** `{DEFAULT_BRANCH}`\n"
            "**Scope:** Vertical spell batches per scene/journey — **not** bulk 319 spells.\n\n"
            "Same three-step pattern: dataset → generated pytest → engine loader last.\n"
        ),
    }
    body = templates.get(slug)
    if not body:
        raise KeyError(slug)
    return body.strip()


def write_payload_for_row(table_num: int, *, dry_run: bool) -> dict:
    meta = TRANCHE_META.get(table_num)
    if meta is None:
        raise ValueError(f"no tranche mapping for EXECUTION_SEQUENCE table row {table_num}")
    slug, tranche, title = meta
    writer_name = WRITER_SCRIPTS.get(slug)
    if writer_name:
        script = REPO / "tools" / writer_name
        if script.is_file() and not dry_run:
            proc = subprocess.run(
                [sys.executable, str(script)],
                cwd=REPO,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"{writer_name} failed: {proc.stderr or proc.stdout}")
            if PAYLOAD_PATH.is_file():
                return json.loads(PAYLOAD_PATH.read_text(encoding="utf-8"))
            raise FileNotFoundError(PAYLOAD_PATH)
        if script.is_file() and dry_run and PAYLOAD_PATH.is_file():
            return json.loads(PAYLOAD_PATH.read_text(encoding="utf-8"))

    payload = _inline_payload(slug, tranche, title)
    if not dry_run:
        PAYLOAD_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def validate_payload_file() -> int:
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR), str(PAYLOAD_PATH)],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or proc.stdout)
    return proc.returncode


def _normalize_sha(sha: str) -> str:
    return sha.strip().lower()


def _sha_matches(a: str, b: str) -> bool:
    a, b = _normalize_sha(a), _normalize_sha(b)
    if a == b:
        return True
    return a.startswith(b[:12]) or b.startswith(a[:12])


def _skip(msg: str) -> int:
    print(f"ci_autoadvance SKIP: {msg}", file=sys.stderr)
    return 2


def _error(msg: str) -> int:
    print(f"ci_autoadvance ERROR: {msg}", file=sys.stderr)
    return 1


def run(args: argparse.Namespace) -> int:
    branch = args.branch or DEFAULT_BRANCH
    head_sha = args.head_sha
    if not head_sha:
        return _error("--head-sha is required")

    if not EXECUTION_SEQUENCE.is_file():
        return _error(f"missing {EXECUTION_SEQUENCE}")

    gates = _load_agent_gates()
    origin_tip = gates._origin_tip_sha()  # noqa: SLF001 — shared CI helper
    if not origin_tip:
        return _skip(f"origin/{branch} tip unavailable; cannot verify --head-sha")
    if not _sha_matches(head_sha, origin_tip):
        return _skip(
            f"--head-sha {head_sha[:12]} does not match origin/{branch} tip {origin_tip[:12]}"
        )

    conclusion = gates._latest_ci_conclusion(head_sha)  # noqa: SLF001
    verification_basis_sha: str | None = None
    matrix_reason: str | None = None
    if args.require_ci_success:
        if conclusion in (None, "unknown", "in_progress"):
            return _skip(f"CI not completed for {head_sha[:12]} (status={conclusion})")
        if conclusion != "success":
            return _skip(f"CI conclusion={conclusion} for {head_sha[:12]}")
        matrix_ok, matrix_reason, basis_sha = gates.ci_autoadvance_matrix_verification(head_sha)
        if matrix_ok is None:
            return _skip(
                f"CI verification basis unverified for {head_sha[:12]} ({matrix_reason})"
            )
        if not matrix_ok:
            return _skip(
                f"CI verification basis failed for {head_sha[:12]} ({matrix_reason})"
            )
        verification_basis_sha = basis_sha or head_sha

    if PENDING_PATH.is_file():
        try:
            pending = json.loads(PENDING_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pending = {}
        if pending.get("ready") and pending.get("head_sha"):
            if _sha_matches(pending["head_sha"], head_sha) and pending.get("spawned") is not True:
                return _skip(
                    f"pending spawn already prepared for {head_sha[:12]} "
                    f"(tranche={pending.get('tranche')})"
                )

    stab = subprocess.run(
        [sys.executable, str(REPO / "tools" / "agent_gates.py"), "stability-gate", "--working-tree"],
        cwd=REPO,
    )
    if stab.returncode != 0:
        return _skip("stability-gate blocked (origin tip CI failure with product dirty tree)")

    table_text = EXECUTION_SEQUENCE.read_text(encoding="utf-8")
    rows = parse_execution_sequence_table(table_text)
    target = first_pending_srd_row(rows)
    if target is None:
        return _skip("no actionable SRD import row (5–9) in EXECUTION_SEQUENCE §2")

    slug, tranche, _title = TRANCHE_META[target.table_num]

    try:
        payload = write_payload_for_row(target.table_num, dry_run=args.dry_run)
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        return _error(str(exc))

    if args.dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "execution_row": target.table_num,
                    "tranche": tranche,
                    "slug": slug,
                    "payload_preview": payload,
                },
                indent=2,
            )
        )
        return 0

    if not PAYLOAD_PATH.is_file():
        return _error(f"expected payload at {PAYLOAD_PATH}")

    if validate_payload_file() != 0:
        return _error("validate_coordinator_task.py failed")

    body = PAYLOAD_PATH.read_bytes()
    payload_sha256 = hashlib.sha256(body).hexdigest()
    pending_doc = {
        "head_sha": origin_tip or head_sha,
        "branch": branch,
        "execution_row": target.table_num,
        "execution_title": target.title,
        "tranche": tranche,
        "tranche_slug": slug,
        "payload_path": str(PAYLOAD_PATH.relative_to(REPO)).replace("\\", "/"),
        "payload_sha256": payload_sha256,
        "spawn_subagent_type": (payload.get("arguments") or payload).get(
            "subagent_type", "nightly-game-dev"
        ),
        "model": (payload.get("arguments") or payload).get("model", "composer-2.5"),
        "verification_basis_sha": verification_basis_sha if args.require_ci_success else None,
        "verification_reason": matrix_reason if args.require_ci_success else None,
        "ready": True,
        "spawned": False,
    }
    PENDING_PATH.parent.mkdir(parents=True, exist_ok=True)
    PENDING_PATH.write_text(json.dumps(pending_doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(pending_doc, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head-sha", required=True, help="CI event head SHA (full or prefix)")
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--dry-run", action="store_true", help="No payload/pending writes (parse only)")
    parser.add_argument(
        "--no-require-ci-success",
        dest="require_ci_success",
        action="store_false",
        help="Skip CI conclusion check (tests/local only)",
    )
    parser.set_defaults(require_ci_success=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
