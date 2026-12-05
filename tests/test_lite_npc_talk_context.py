"""Lite DM: generic NPC talk resolves against available ScenePackage interactions."""

from __future__ import annotations

import pytest

from app.director.chapter_one_catalog import CORRIDOR, MARKET, SHRINE
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str, **flags):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def _ids(pkg) -> set[str]:
    return {i["interaction_id"] for i in pkg["interactions"]}


def _ui_ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


@pytest.mark.parametrize(
    "phrase",
    [
        "talk to Caldus",
        "speak with Caldus",
        "Promluvím s Caldusem",
        "Chci si promluvit s Caldusem",
    ],
)
def test_fresh_shrine_generic_talk_selects_active_bell_quest(phrase):
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    assert "shrine.talk_caldus_bell" in _ids(pkg)
    assert "shrine.speak_caldus" not in _ids(pkg)
    proposal = lite_interpret(phrase, pkg, language="cs" if "Caldusem" in phrase or "promluvit" in phrase else "en")
    assert proposal is not None
    assert proposal.interaction_id == "shrine.talk_caldus_bell"
    assert proposal.normalized_action == "talk to Caldus about the shrine bell"
    assert not proposal.narrative_only
    assert not proposal.needs_clarification


def test_specific_bell_vault_ledger_commands_stay_precise():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    bell = lite_interpret("talk to Caldus about the shrine bell", pkg)
    assert bell and bell.interaction_id == "shrine.talk_caldus_bell"

    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["bell_acquired"] = True
    hero.quest_flags["bell_quest_complete"] = True
    pkg = build_scene_package(hero)
    vault = lite_interpret("talk to Caldus about the vault", pkg)
    assert vault and vault.interaction_id == "shrine.talk_caldus_vault"

    hero.quest_flags["vault_hint_given"] = True
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["bandit_shrine_evidence"] = True
    pkg = build_scene_package(hero)
    assert "shrine.present_bandit_ledger" in _ids(pkg)
    ledger = lite_interpret("show Caldus the bandit ledger", pkg)
    assert ledger and ledger.interaction_id == "shrine.present_bandit_ledger"


def test_caldus_generic_talk_tracks_quest_state():
    _, hero = _hero(SHRINE)

    pkg = build_scene_package(hero)
    assert lite_interpret("talk to Caldus", pkg).interaction_id == "shrine.talk_caldus_bell"
    assert "shrine.speak_caldus" not in _ui_ids(pkg)

    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    assert "shrine.speak_caldus" in _ids(pkg)
    assert lite_interpret("talk to Caldus", pkg).interaction_id == "shrine.speak_caldus"

    hero.quest_flags["bell_acquired"] = True
    hero.inventory.append("shrine bell")
    pkg = build_scene_package(hero)
    assert "shrine.return_bell" in _ids(pkg)
    assert lite_interpret("talk to Caldus", pkg).interaction_id == "shrine.return_bell"

    hero.quest_flags["bell_quest_complete"] = True
    hero.inventory = [item for item in hero.inventory if item.casefold() != "shrine bell"]
    pkg = build_scene_package(hero)
    assert lite_interpret("talk to Caldus", pkg).interaction_id == "shrine.talk_caldus_vault"


def test_mara_and_nib_generic_talk_still_map():
    _, mara_hero = _hero(CORRIDOR)
    mara_pkg = build_scene_package(mara_hero)
    assert lite_interpret("talk to Mara", mara_pkg).interaction_id == "corridor.talk_mara"
    assert lite_interpret("Promluvím s Marou", mara_pkg, language="cs").interaction_id == "corridor.talk_mara"

    _, nib_hero = _hero(MARKET)
    nib_pkg = build_scene_package(nib_hero)
    assert lite_interpret("talk to Nib", nib_pkg).interaction_id == "market.speak_nib"


def test_generic_talk_clarifies_when_multiple_npc_threads_available():
    package = {
        "npcs_present": [{"npc_id": "caldus", "name": "Caldus", "talk_available": True}],
        "interactions": [
            {
                "interaction_id": "shrine.talk_caldus_bell",
                "label": "Talk to Caldus about the shrine bell",
                "category": "talk",
                "suggested_action_text": "talk to Caldus about the shrine bell",
            },
            {
                "interaction_id": "shrine.talk_caldus_vault",
                "label": "Ask Caldus about the Vault",
                "category": "talk",
                "suggested_action_text": "talk to Caldus about the vault of echoes",
            },
        ],
    }
    proposal = lite_interpret("talk to Caldus", package)
    assert proposal is not None
    assert proposal.needs_clarification
    assert proposal.interaction_id is None
    assert proposal.clarification_question
    assert "bell" in proposal.clarification_question.casefold() or "vault" in proposal.clarification_question.casefold()


def test_absent_npc_is_not_mapped_across_locations():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    assert "corridor.talk_mara" not in _ids(pkg)
    proposal = lite_interpret("talk to Mara", pkg)
    assert proposal is not None
    assert proposal.interaction_id is None
    assert proposal.interaction_id != "corridor.talk_mara"


def test_fresh_shrine_ui_does_not_resurrect_competing_speak_chip():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    assert "shrine.talk_caldus_bell" in _ui_ids(pkg) or any(
        s.get("action") == "talk to Caldus about the shrine bell" for s in pkg["ui_suggestions"]
    )
    assert "shrine.speak_caldus" not in _ui_ids(pkg)
