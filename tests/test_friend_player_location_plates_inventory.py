"""Master queue item 24 — friend-path location plates inventory."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
REGISTRY = REPO / "docs" / "friend-player-location-plates-inventory.json"
STATE = REPO / "docs" / "NIGHTLY_DEVELOPMENT_STATE.md"
PUBLIC = REPO / "frontend" / "public"


def _load_gates():
    spec = importlib.util.spec_from_file_location(
        "agent_gates", REPO / "tools" / "agent_gates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_friend_player_location_plates_inventory_gate():
    import argparse

    g = _load_gates()
    assert g.cmd_friend_player_location_plates_inventory(argparse.Namespace()) == 0


def test_friend_player_location_plates_state_checkbox_when_done():
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if payload.get("status") != "DONE":
        pytest.skip("registry not DONE yet")
    state = STATE.read_text(encoding="utf-8")
    assert "**24**" in state
    locations = payload.get("locations") or []
    assert len(locations) == 9
    for row in locations:
        rel = (row.get("orient_asset") or {}).get("public_path", "").lstrip("/")
        assert rel and (PUBLIC / rel).is_file(), f"missing plate file for {row.get('canonical_name_en')}"
    assert payload.get("gap_deferred") == []
    assert payload.get("gdd_eight_of_nine_exemption") is None


def test_location_plates_registry_lists_distinct_webp_paths():
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    paths = [
        row["orient_asset"]["public_path"]
        for row in payload["locations"]
        if row.get("orient_asset")
    ]
    assert len(paths) == 9
    assert len(set(paths)) == 9