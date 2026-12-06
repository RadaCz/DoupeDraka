"""Alpha Stage B — Market / Shrine ScenePackage facts on the bell → vault path."""

from __future__ import annotations

from app.director.chapter_one_catalog import MARKET, SHRINE
from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS
from app.engine.service import GameEngine


def _hero(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Alpha Stage B", "human", "fighter")
    for key, value in flags.items():
        hero.quest_flags[key] = value
    return hero


def test_market_fact_guides_ask_nib_after_bell_quest_accepted():
    hero = _hero(bell_quest_accepted=True)
    hero.location = MARKET
    pkg = build_scene_package(hero)
    assert pkg is not None
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "nib" in blob and "bell" in blob
    ids = {row["interaction_id"] for row in pkg["ui_suggestions"]}
    assert "market.ask_nib_bell" in ids


def test_market_ask_nib_fact_clears_after_bell_acquired():
    hero = _hero(bell_quest_accepted=True, bell_acquired=True)
    hero.location = MARKET
    pkg = build_scene_package(hero)
    assert pkg is not None
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "ask him about the shrine bell" not in blob


def test_shrine_vault_unlocked_fact_preps_bell_warden_path():
    hero = _hero(bell_quest_complete=True, vault_unlocked=True)
    hero.location = SHRINE
    pkg = build_scene_package(hero)
    assert pkg is not None
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "vault of echoes" in blob
    assert "bell warden" in blob
    assert FLAG_VAULT_BRIEFED_BANDITS not in hero.quest_flags or not hero.quest_flags.get(
        FLAG_VAULT_BRIEFED_BANDITS
    )


def test_shrine_vault_unlocked_fact_defers_when_bandit_briefed():
    hero = _hero(
        bell_quest_complete=True,
        vault_unlocked=True,
        **{FLAG_VAULT_BRIEFED_BANDITS: True},
    )
    hero.location = SHRINE
    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = pkg["description_facts"]
    assert not any("stands open through the sunken corridor" in f.casefold() for f in facts)
    assert any("bandit ledger" in f.casefold() or "bell chorus" in f.casefold() for f in facts)
