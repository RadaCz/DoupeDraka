"""Engine objective_hint overlays consumed by frontend scenePrompt (no FE flag trees)."""

from __future__ import annotations

from app.engine.quests import chapter_one_objective_overlay
from app.engine.service import GameEngine

_SHRINE = "The Shrine of the Forgotten"


def _hero(flags: dict[str, bool], location: str):
    hero = GameEngine().create_character(1, "Prompt", "human", "fighter")
    hero.quest_flags = dict(flags)
    hero.location = location
    return hero


def test_chapter_coda_objective_at_shrine():
    hero = _hero(
        {"chapter_one_complete": True, "caldus_warden_victory_reported": False},
        _SHRINE,
    )
    overlay = chapter_one_objective_overlay(hero)
    assert "Bell Warden fell" in overlay["objective_hint"]
    assert overlay["objective_location"] == _SHRINE


def test_ledger_traded_vault_prep_objective():
    hero = _hero(
        {
            "nib_ledger_traded_for_bell": True,
            "vault_unlocked": True,
            "vault_briefed_bandits": False,
        },
        "The Vault of Echoes",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert "traded the ledger" in overlay["objective_hint"].lower()