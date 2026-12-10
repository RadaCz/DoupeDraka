"""Caldus ledger briefing must change mid-chapter Corridor options + Mara talk."""

from __future__ import annotations

from app.campaign_facts import recall_lines_for_context, record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import (
    FLAG_VAULT_BRIEFED_BANDITS,
    FLAG_VAULT_BRIEFED_BANDITS_SPENT,
    FLAG_WARDEN_BELL_WEAKNESS,
    FLAG_WARDEN_WEAKNESS_SPENT,
)
from app.engine.service import GameEngine

CORRIDOR = "The Sunken Corridor"
VAULT = "The Vault of Echoes"
SHRINE = "The Shrine of the Forgotten"


def _hero(**flags):
    game = GameEngine()
    hero = game.create_character(930_001, "BriefCorridor", "human", "fighter")
    hero.level = 3
    hero.location = CORRIDOR
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["bell_quest_complete"] = True
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True
    hero.quest_flags.update(flags)
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_vault_brief_unlocks_corridor_chorus_chip_and_mara_talk():
    game, hero = _hero(**{FLAG_VAULT_BRIEFED_BANDITS: True})
    record_fact_for_quest_flag(hero, FLAG_VAULT_BRIEFED_BANDITS)

    pkg = build_scene_package(hero)
    assert "corridor.press_vault_chorus_tip" in _ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "chorus" in facts or "wisdom" in facts

    recall = " ".join(
        recall_lines_for_context(hero, location=CORRIDOR, npc_id="mara")
    ).casefold()
    assert "chorus" in recall or "ledger" in recall or "wisdom" in recall

    before = dict(hero.quest_flags)
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "chorus" in text or "wisdom" in text
    assert "vault" in text
    assert hero.quest_flags == before

    travel, _ = game.resolve_action(hero, "travel to The Vault of Echoes", None)
    assert travel.state_changed
    assert hero.location == VAULT


def test_spent_brief_hides_corridor_chorus_chip():
    _, hero = _hero(
        **{
            FLAG_VAULT_BRIEFED_BANDITS: True,
            FLAG_VAULT_BRIEFED_BANDITS_SPENT: True,
        }
    )
    pkg = build_scene_package(hero)
    assert "corridor.press_vault_chorus_tip" not in _ids(pkg)


def test_freed_captive_prefers_chalk_chip_over_duplicate_chorus_travel():
    _, hero = _hero(
        mc_freed_prisoner=True,
        **{FLAG_VAULT_BRIEFED_BANDITS: True},
    )
    pkg = build_scene_package(hero)
    assert "corridor.follow_scribe_chalk" in _ids(pkg)
    assert "corridor.press_vault_chorus_tip" not in _ids(pkg)


def test_brief_corridor_survives_reload_shape():
    game, hero = _hero(**{FLAG_VAULT_BRIEFED_BANDITS: True})
    record_fact_for_quest_flag(hero, FLAG_VAULT_BRIEFED_BANDITS)
    game2 = GameEngine()
    hero2 = game2.create_character(930_002, "BriefReload", "human", "fighter")
    hero2.location = CORRIDOR
    hero2.quest_flags = dict(hero.quest_flags)
    record_fact_for_quest_flag(hero2, FLAG_VAULT_BRIEFED_BANDITS)
    pkg = build_scene_package(hero2)
    assert "corridor.press_vault_chorus_tip" in _ids(pkg)
    talk, _ = game2.resolve_action(hero2, "talk to Mara", None)
    assert "chorus" in " ".join(talk.events).casefold() or "wisdom" in " ".join(
        talk.events
    ).casefold()


def test_echo_flaw_unlocks_corridor_chip_until_spent():
    _, ready = _hero(**{FLAG_WARDEN_BELL_WEAKNESS: True})
    pkg = build_scene_package(ready)
    assert "corridor.press_vault_echo_flaw" in _ids(pkg)

    _, spent = _hero(
        **{
            FLAG_WARDEN_BELL_WEAKNESS: True,
            FLAG_WARDEN_WEAKNESS_SPENT: True,
        }
    )
    assert "corridor.press_vault_echo_flaw" not in _ids(build_scene_package(spent))

    _, freed_wins = _hero(
        mc_freed_prisoner=True,
        **{FLAG_WARDEN_BELL_WEAKNESS: True},
    )
    freed_ids = _ids(build_scene_package(freed_wins))
    assert "corridor.follow_scribe_chalk" in freed_ids
    assert "corridor.press_vault_echo_flaw" not in freed_ids
