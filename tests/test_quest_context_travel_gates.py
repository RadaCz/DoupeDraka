"""ScenePackage quest_context must carry engine travel gates for the chapter-one map."""

from __future__ import annotations

from app.director.chapter_one_catalog import build_quest_context
from app.engine.locations import chapter_one_travel_gates, travel_allowed, travel_lock_reason
from app.engine.service import GameEngine

VAULT = "The Vault of Echoes"
PIT = "The Bell Warden's Pit"


def _hero(flags: dict[str, bool] | None = None):
    hero = GameEngine().create_character(1, "Map", "human", "fighter")
    hero.quest_flags = dict(flags or {})
    return hero


def test_build_quest_context_exposes_travel_gates():
    hero = _hero({"bell_quest_complete": True})
    ctx = build_quest_context(hero)
    assert ctx["chapter_one_travel_gates"] == chapter_one_travel_gates(hero.quest_flags)
    vault = ctx["chapter_one_travel_gates"][VAULT]
    assert vault["allowed"] is travel_allowed(VAULT, hero.quest_flags)
    assert vault["lock_reason"] == travel_lock_reason(VAULT, hero.quest_flags)


def test_travel_gates_unlock_when_vault_open():
    hero = _hero({"vault_unlocked": True})
    gates = chapter_one_travel_gates(hero.quest_flags)
    assert gates[VAULT]["allowed"] is True
    assert gates[VAULT]["lock_reason"] is None
    assert gates[PIT]["allowed"] is True