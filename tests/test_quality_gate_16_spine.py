"""Master queue item 16 — primary Chapter One spine CI gate registry."""

import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
REGISTRY = REPO / "docs" / "quality-gate-16-spine.json"
HARNESS_CONFIG = REPO / "frontend" / "e2e" / "e2e-harness-config.mjs"
STATE = REPO / "docs" / "NIGHTLY_DEVELOPMENT_STATE.md"


def _load_gates():
    spec = importlib.util.spec_from_file_location(
        "agent_gates", REPO / "tools" / "agent_gates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_quality_gate_16_registry_valid_and_spine_exists():
    import argparse

    g = _load_gates()
    assert g.cmd_quality_gate_16_contracts(argparse.Namespace()) == 0
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    spec_rel = payload["primary_spine"]["spec_path"]
    assert (REPO / spec_rel).is_file()


def test_quality_gate_16_harness_journey_spine_schedules_primary_spec():
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    spine_rel = payload["primary_spine"]["spec_path"]
    spine_base = Path(spine_rel).name
    dedicated_key = payload["primary_spine"]["harness_dedicated_key"]
    harness_src = HARNESS_CONFIG.read_text(encoding="utf-8")
    assert f"{dedicated_key}:" in harness_src
    assert spine_rel.replace("\\", "/") in harness_src or spine_base in harness_src
    m = re.search(
        r"export const JOURNEY_SPINE_PHASES = \[(.*?)\];",
        harness_src,
        re.DOTALL,
    )
    assert m, "JOURNEY_SPINE_PHASES missing from harness config"
    first_phase = m.group(1).strip().split("\n", 1)[0]
    assert dedicated_key in first_phase, (
        "quality-gate-16 primary_spine harness_dedicated_key must be first journey-spine phase"
    )


def test_quality_gate_16_state_master_row_done():
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if payload.get("status") != "DONE":
        pytest.skip("registry not DONE yet")
    state = STATE.read_text(encoding="utf-8")
    assert re.search(r"\|\s*\*\*16\*\*\s*\|\s*\*\*DONE\*\*", state), (
        "STATE master queue row 16 must be DONE when registry is DONE"
    )
    assert re.search(r"\|\s*\*\*5\*\*\s*\|\s*\*\*DONE\*\*", state), (
        "STATE Produktová fronta #5 must be DONE when item 16 lands"
    )


def test_queue_dod_blocked_when_quality_gate_16_not_done(monkeypatch, tmp_path):
    g = _load_gates()
    import argparse

    backup = REGISTRY.read_text(encoding="utf-8")
    pending = json.loads(backup)
    pending["status"] = "QUEUED"
    REGISTRY.write_text(json.dumps(pending, indent=2) + "\n", encoding="utf-8")
    monkeypatch.setattr(
        g,
        "staged_paths",
        lambda: ["frontend/src/screens/Foo.tsx"],
    )
    if g.DOD_STAMP_PATH.is_file():
        g.DOD_STAMP_PATH.unlink()
    try:
        with pytest.raises(SystemExit):
            g.cmd_queue_dod_require(argparse.Namespace())
    finally:
        REGISTRY.write_text(backup, encoding="utf-8")