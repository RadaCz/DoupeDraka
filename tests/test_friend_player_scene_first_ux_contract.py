"""Master queue item 20 — scene-first UX build contract registry."""

import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
REGISTRY = REPO / "docs" / "friend-player-scene-first-ux-contract.json"
STATE = REPO / "docs" / "NIGHTLY_DEVELOPMENT_STATE.md"


def _load_gates():
    spec = importlib.util.spec_from_file_location(
        "agent_gates", REPO / "tools" / "agent_gates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_friend_player_scene_first_ux_contract_gate():
    import argparse

    g = _load_gates()
    assert g.cmd_friend_player_scene_first_ux_contract(argparse.Namespace()) == 0


def test_friend_player_scene_first_state_master_row_done():
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if payload.get("status") != "DONE":
        pytest.skip("registry not DONE yet")
    state = STATE.read_text(encoding="utf-8")
    assert re.search(r"\|\s*\*\*20\*\*\s*\|\s*\*\*DONE\*\*", state), (
        "STATE master queue row 20 must be DONE when registry is DONE"
    )