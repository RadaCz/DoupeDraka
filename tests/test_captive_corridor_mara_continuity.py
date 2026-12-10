"""Vault captive fate must change mid-chapter Corridor options + Mara talk (not only Pit/coda)."""

from __future__ import annotations

from app.campaign_facts import recall_lines_for_context, record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

VAULT = "The Vault of Echoes"
CORRIDOR = "The Sunken Corridor"


def _hero(**flags):
    game = GameEngine()
    hero = game.create_character(920_001, "CaptiveCorridor", "human", "fighter")
    hero.level = 3
    hero.location = CORRIDOR
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["bell_quest_complete"] = True
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True
    hero.quest_flags.update(flags)
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def _object_ids(pkg) -> set[str]:
    return {o["object_id"] for o in pkg.get("objects") or []}


def test_freed_captive_unlocks_corridor_chalk_chip_and_mara_talk():
    game, hero = _hero(mc_freed_prisoner=True)
    record_fact_for_quest_flag(hero, "mc_freed_prisoner")

    pkg = build_scene_package(hero)
    assert "corridor.follow_scribe_chalk" in _ids(pkg)
    assert "corridor.return_answering_chains" not in _ids(pkg)
    assert "corridor_scribe_chalk_marks" in _object_ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "scribe" in facts or "chalk" in facts

    recall = " ".join(
        recall_lines_for_context(hero, location=CORRIDOR, npc_id="mara")
    ).casefold()
    assert "freed" in recall or "scribe" in recall

    before = dict(hero.quest_flags)
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "scribe" in text or "chalk" in text
    assert "vault" in text
    assert hero.quest_flags == before

    travel, _ = game.resolve_action(hero, "travel to The Vault of Echoes", None)
    assert travel.state_changed
    assert hero.location == VAULT


def test_abandoned_captive_unlocks_different_corridor_chip():
    game, hero = _hero(mc_abandoned_prisoner=True)
    record_fact_for_quest_flag(hero, "mc_abandoned_prisoner")

    pkg = build_scene_package(hero)
    assert "corridor.return_answering_chains" in _ids(pkg)
    assert "corridor.follow_scribe_chalk" not in _ids(pkg)
    assert "corridor_answering_chain_echo" in _object_ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "chain" in facts or "prisoner" in facts

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "chain" in text or "prisoner" in text
    assert "scribe" not in text
    assert "chalk" not in text


def test_no_captive_choice_keeps_corridor_without_chalk_chip():
    _, hero = _hero()
    pkg = build_scene_package(hero)
    assert "corridor.follow_scribe_chalk" not in _ids(pkg)
    assert "corridor.return_answering_chains" not in _ids(pkg)
    assert "corridor_scribe_chalk_marks" not in _object_ids(pkg)
    assert "corridor_answering_chain_echo" not in _object_ids(pkg)


def test_freed_corridor_option_survives_reload_shape():
    game, hero = _hero(mc_freed_prisoner=True)
    record_fact_for_quest_flag(hero, "mc_freed_prisoner")
    game2 = GameEngine()
    hero2 = game2.create_character(920_002, "CaptiveReload", "human", "fighter")
    hero2.location = CORRIDOR
    hero2.quest_flags = dict(hero.quest_flags)
    record_fact_for_quest_flag(hero2, "mc_freed_prisoner")
    pkg = build_scene_package(hero2)
    assert "corridor.follow_scribe_chalk" in _ids(pkg)
    talk, _ = game2.resolve_action(hero2, "talk to Mara", None)
    assert "scribe" in " ".join(talk.events).casefold() or "chalk" in " ".join(talk.events).casefold()
