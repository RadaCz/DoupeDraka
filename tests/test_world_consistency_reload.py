"""High-value world-consistency checks across serialize/reload + next scene."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.engine.equipment import load_character_state
from app.engine.models import CharacterState, RollResult
from app.engine.service import GameEngine
from app.narration_dossier import scene_dossier_for_character


def _round_trip(hero: CharacterState) -> CharacterState:
    payload = encode_character_state(asdict(hero))
    return load_character_state(decode_character_state(payload))


def test_bell_quest_chain_survives_reload_and_informs_dossier(monkeypatch):
    game = GameEngine()
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda _hero, _skill, _dc: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    hero = game.create_character(1, "Consistency", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"

    accept, _ = game.resolve_action(hero, "talk to Caldus about the shrine bell", None)
    assert accept.state_changed
    assert hero.quest_flags.get("bell_quest_accepted")

    hero = _round_trip(hero)
    assert hero.quest_flags.get("bell_quest_accepted")
    assert hero.location == "The Shrine of the Forgotten"

    hero.location = "The Goblin Market"
    nib, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert nib.state_changed
    assert hero.quest_flags.get("bell_acquired")
    assert any(item.casefold() == "shrine bell" for item in hero.inventory)

    hero = _round_trip(hero)
    assert hero.quest_flags.get("bell_acquired")
    assert any(item.casefold() == "shrine bell" for item in hero.inventory)

    inventory_before = [item.casefold() for item in hero.inventory]
    again, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert [item.casefold() for item in hero.inventory].count("shrine bell") == 1
    assert inventory_before == [item.casefold() for item in hero.inventory]
    assert not again.state_changed or again.action_rejected

    hero.location = "The Shrine of the Forgotten"
    ret, _ = game.resolve_action(hero, "return the shrine bell to Caldus", None)
    assert ret.state_changed
    assert hero.quest_flags.get("bell_quest_complete")
    assert not any(item.casefold() == "shrine bell" for item in hero.inventory)

    hero = _round_trip(hero)
    assert hero.quest_flags.get("bell_quest_complete")
    dossier = scene_dossier_for_character(hero)
    quests = dossier.get("quests") or {}
    completed = quests.get("completed_step_ids") or []
    assert "bell_quest_complete" in completed
    assert (dossier.get("location") or {}).get("name") == "The Shrine of the Forgotten"


def test_mara_warning_survives_reload_for_next_scene():
    game = GameEngine()
    hero = game.create_character(1, "MaraPath", "human", "fighter")
    hero.location = "The Sunken Corridor"

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk is not None
    assert talk.state_changed
    assert hero.quest_flags.get("mara_warned")
    hero = _round_trip(hero)
    assert hero.quest_flags.get("mara_warned")
    recall = recall_campaign_facts(hero, location="The Sunken Corridor", npc_id="mara")
    assert recall
    assert any("mara" in str(row.get("fact_id", "")).lower() for row in recall)


def test_bandit_refusal_survives_reload_without_flipping_to_consent():
    from app.engine.moral_choices import try_moral_choice

    game = GameEngine()
    hero = game.create_character(1, "Moral", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.quest_flags["bandit_bounty_read"] = True

    outcome = try_moral_choice(hero, "ignore the wounded bandit")
    assert outcome is not None
    accepted, _msg, changed = outcome
    assert accepted is False and changed
    assert hero.quest_flags.get("mc_refused_bandit")
    assert not hero.quest_flags.get("mc_helped_bandit")

    hero = _round_trip(hero)
    assert hero.quest_flags.get("mc_refused_bandit")
    assert not hero.quest_flags.get("mc_helped_bandit")
