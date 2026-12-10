"""Crypt claw marks on the sarcophagus lid → study/claim OPTIONS (survey is not a dead end)."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.crypt_relic import FLAG_SARCOPHAGUS_INSPECTED
from app.engine.discoveries import clue_flag, location_slug, track_flag
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from tests.combat_turn_helpers import resolve_combat_action_for_simulation, sync_combatant


def _crypt_hero(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Claw", "human", "fighter")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags.update(flags)
    return game, hero


def _finish_open_combat(game: GameEngine, hero, monster: MonsterState | None) -> None:
    active = monster
    if active is None and hero.combatant:
        active = MonsterState(**hero.combatant)
    sync_combatant(hero, active)
    for _ in range(120):
        if not hero.in_combat:
            return
        if hero.hp <= 0:
            game._recover_from_combat_defeat(hero)
            hero.hp = max(hero.max_hp // 2, 1)
            hero.death_state = "alive"
            return
        hero.hp = max(hero.hp, hero.max_hp)
        if active is None and hero.combatant:
            active = MonsterState(**hero.combatant)
        name = active.name if active else "foe"
        _, active = resolve_combat_action_for_simulation(game, hero, f"attack {name}", active)
        sync_combatant(hero, active)


def test_inspect_claw_marks_opens_study_options_and_object():
    game, hero = _crypt_hero()
    result, _ = game.resolve_action(hero, "inspect the claw marks on the sarcophagus lid", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SARCOPHAGUS_INSPECTED)
    assert hero.quest_flags.get(clue_flag(location_slug("The Forgotten Crypt")))
    assert any(
        f.get("fact_id") == "clue:crypt:claw_marks_lid" for f in (hero.campaign_facts or [])
    )
    assert any(
        f.get("fact_id") == "clue:crypt:sarcophagus_opened" for f in (hero.campaign_facts or [])
    )
    assert any("Study" in line or "ward" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "crypt.investigate_relic" in ix_ids
    assert "crypt.inspect_claw_marks" not in ix_ids
    assert "crypt.inspect_sarcophagus" not in ix_ids
    sarc = next(o for o in pkg["objects"] if o["object_id"] == "crypt_sarcophagus")
    assert sarc["state"] == "warded"
    assert any("claw" in fact.casefold() for fact in pkg["description_facts"])


def test_crypt_survey_clue_sets_sarcophagus_inspected_and_study_chip():
    game, hero = _crypt_hero()
    # Track first, then clue (claw marks) — explore grants primary discoveries in order.
    slug = location_slug("The Forgotten Crypt")
    hero.quest_flags[track_flag(slug)] = True
    result, monster = game.resolve_action(hero, "explore the crypt", None)
    assert result.state_changed
    if hero.in_combat or monster is not None:
        _finish_open_combat(game, hero, monster)
        assert not hero.in_combat
    assert hero.quest_flags.get(clue_flag(slug))
    assert hero.quest_flags.get(FLAG_SARCOPHAGUS_INSPECTED)
    assert any("claw" in line.casefold() for line in result.events)
    assert any("study" in line.casefold() or "ward" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert "crypt.investigate_relic" in {row["interaction_id"] for row in pkg["interactions"]}


def test_caldus_notices_claw_marks_before_claim():
    game, hero = _crypt_hero(crypt_sarcophagus_inspected=True, disc_clue_forgotten_crypt=True)
    record_fact_for_quest_flag(hero, "disc_clue_forgotten_crypt")
    record_fact_for_quest_flag(hero, FLAG_SARCOPHAGUS_INSPECTED)
    hero.location = "The Shrine of the Forgotten"
    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("claw" in line.casefold() or "crypt" in line.casefold() for line in caldus.events)
    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    assert any("claw" in fact.casefold() or "crypt" in fact.casefold() for fact in shrine_pkg["description_facts"])


def test_claw_marks_persist_across_reload_shape():
    game, hero = _crypt_hero()
    game.resolve_action(hero, "study the claw marks on the lid", None)
    assert hero.quest_flags[FLAG_SARCOPHAGUS_INSPECTED] is True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert "crypt.investigate_relic" in {row["interaction_id"] for row in pkg["interactions"]}
    assert any(
        f.get("fact_id") == "clue:crypt:claw_marks_lid" for f in (hero.campaign_facts or [])
    )
