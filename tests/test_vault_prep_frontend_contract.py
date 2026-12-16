"""Vault prep chips must come from ScenePackage ui_suggestions — no FE flag duplicate."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GAME_ACTIONS = REPO / "frontend" / "src" / "game" / "gameActions.ts"


def test_game_actions_does_not_define_resolve_vault_prep_chips():
    text = GAME_ACTIONS.read_text(encoding="utf-8")
    assert "resolveVaultPrepChips" not in text
    assert "warden_bell_weakness" not in text