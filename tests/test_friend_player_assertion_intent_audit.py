"""Master queue item 18 — assertion–intent audit for item-17 beats."""

import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
AUDIT = REPO / "docs" / "friend-player-assertion-intent-audit.json"
STATE = REPO / "docs" / "NIGHTLY_DEVELOPMENT_STATE.md"


def _load_gates():
    spec = importlib.util.spec_from_file_location(
        "agent_gates", REPO / "tools" / "agent_gates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_friend_player_assertion_intent_audit_contract():
    import argparse

    g = _load_gates()
    assert g.cmd_friend_player_assertion_intent_audit(argparse.Namespace()) == 0


def test_friend_player_assertion_intent_state_master_row_done():
    payload = json.loads(AUDIT.read_text(encoding="utf-8"))
    if payload.get("status") != "DONE":
        pytest.skip("audit registry not DONE yet")
    state = STATE.read_text(encoding="utf-8")
    assert re.search(r"\|\s*\*\*18\*\*\s*\|\s*\*\*DONE\*\*", state), (
        "STATE master queue row 18 must be DONE when audit registry is DONE"
    )