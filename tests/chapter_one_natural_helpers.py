"""Shared natural Chapter One closure runner for campaign bridge tests."""

from __future__ import annotations

import json
import random
from dataclasses import asdict

import pytest

from app.director.scene_package import build_scene_package
from app.engine.equipment import load_character_state
from app.engine.quests import main_quest_step_id
from app.engine.rng_state import bind_engine_rng, capture_engine_rng
from app.engine.service import GameEngine
from app.engine.reactive_spells import has_pending_reaction
from tests.combat_turn_helpers import (
    monster_from_hero,
    resolve_combat_action_for_simulation,
    sync_combatant,
    resolve_pending_ability_choice_for_test,
)

SHRINE = "The Shrine of the Forgotten"
VAULT = "The Vault of Echoes"
PIT = "The Bell Warden's Pit"


def run_natural_chapter_closure(character_class: str, seed: int) -> tuple[GameEngine, object]:
    """Play Chapter One to Caldus warden report without teleports or flag inject."""
    game = GameEngine(random.Random(seed))
    hero = game.create_character(1, "Pilgrim", "human", character_class)

    def act(action):
        result, monster = game.resolve_action(hero, action, monster_from_hero(hero))
        sync_combatant(hero, monster)
        return result

    def fight(*, reopen: str | None = None):
        for _ in range(220):
            if hero.quest_flags.get("chapter_one_complete"):
                return
            if reopen == VAULT and hero.quest_flags.get("vault_first_descent_story_awarded"):
                return
            if not hero.in_combat:
                if reopen == PIT and not hero.quest_flags.get("chapter_one_complete"):
                    if hero.location == "The Whispering Cellar":
                        act("travel to The Sunken Corridor")
                        if hero.in_combat:
                            continue
                    if hero.location == "The Sunken Corridor":
                        act(f"travel to {SHRINE}")
                        if hero.in_combat:
                            continue
                    if hero.location == SHRINE and hero.hp < hero.max_hp:
                        act("long rest")
                    if hero.location == SHRINE:
                        act(f"travel to {VAULT}")
                        if hero.in_combat:
                            continue
                    if hero.location == VAULT:
                        act(f"travel to {PIT}")
                        if hero.in_combat:
                            continue
                    if hero.location == PIT:
                        act("attack the Bell Warden")
                    continue
                if reopen == VAULT and not hero.quest_flags.get("vault_first_descent_story_awarded"):
                    if hero.location == "The Whispering Cellar":
                        act("travel to The Sunken Corridor")
                        if hero.in_combat:
                            continue
                    if hero.location == "The Sunken Corridor":
                        act(f"travel to {SHRINE}")
                        if hero.in_combat:
                            continue
                    if hero.location == SHRINE and hero.hp < hero.max_hp:
                        act("long rest")
                    if hero.location in {SHRINE, "The Sunken Corridor"}:
                        act(f"travel to {VAULT}")
                    continue
                return
            if has_pending_reaction(hero):
                act("cast Shield" if hero.spell_slots.get(1, 0) else "decline reaction")
                continue
            if hero.combat_flags.get("action_used"):
                act("end turn")
                continue
            if hero.second_wind_available and hero.hp <= hero.max_hp // 2:
                act("second wind")
            if not hero.in_combat:
                continue
            if not hero.combatant:
                act("end turn")
                continue
            name = hero.combatant["name"]
            if character_class == "rogue" and not hero.combat_flags.get("bonus_action_used"):
                act("hide")
            if (
                character_class == "cleric"
                and hero.hp <= hero.max_hp // 2
                and hero.spell_slots.get(1, 0)
                and not hero.combat_flags.get("bonus_action_used")
            ):
                act("cast Healing Word")
            if character_class in ("cleric", "wizard"):
                spell = (
                    ("Guiding Bolt" if hero.spell_slots.get(1, 0) else "Sacred Flame")
                    if character_class == "cleric"
                    else ("Magic Missile" if hero.spell_slots.get(1, 0) else "Fire Bolt")
                )
                act(f"cast {spell} at {name}")
                if hero.in_combat and not has_pending_reaction(hero):
                    act("end turn")
            else:
                resolve_combat_action_for_simulation(game, hero, "attack " + name)
                sync_combatant(hero, monster_from_hero(hero))
        pytest.fail("Combat did not settle")

    def reload():
        nonlocal hero, game
        capture_engine_rng(hero, game)
        hero = load_character_state(json.loads(json.dumps(asdict(hero))))
        game = GameEngine()
        bind_engine_rng(hero, game)

    starting_gold = hero.gold
    assert hero.level == 1 and hero.location == "The Whispering Cellar"
    assert build_scene_package(hero)["ui_suggestions"]
    for action in (
        "inspect the stone panel",
        "travel to The Sunken Corridor",
        "talk to Mara",
        "inspect the brass token in the silt",
        f"travel to {SHRINE}",
        "talk to Caldus about the shrine bell",
        "travel to The Goblin Market",
        "confront Nib with the broken-moon brass token",
        "ask Nib about the shrine bell",
        f"travel to {SHRINE}",
        "return the shrine bell to Caldus",
        "talk to Caldus about the vault of echoes",
        f"travel to {VAULT}",
    ):
        act(action)
        if hero.in_combat:
            fight(reopen=VAULT if action == f"travel to {VAULT}" else None)
    if not hero.quest_flags.get("vault_first_descent_story_awarded"):
        act(f"travel to {VAULT}")
        if hero.in_combat:
            fight(reopen=VAULT)
    assert hero.location == VAULT and hero.level >= 3
    assert hero.quest_flags["vault_first_descent_story_awarded"]
    assert hero.quest_flags["bell_quest_complete"]
    assert hero.quest_flags["mara_warned"]
    assert hero.gold == starting_gold + 10
    reload()
    if character_class != "fighter":
        for action in (
            f"travel to {PIT}",
            "inspect the toll carving on the wall",
            f"travel to {VAULT}",
            f"travel to {SHRINE}",
            "ask Caldus about the Warden's tolls",
        ):
            act(action)
            if hero.in_combat:
                fight()
        assert hero.quest_flags["pit_toll_carving_studied"]
    for action in (f"travel to {SHRINE}", "long rest", f"travel to {VAULT}"):
        act(action)
        if hero.in_combat:
            fight()
    if character_class == "wizard":
        act("cast Mage Armor")
    if character_class == "cleric":
        act("cast Shield of Faith")
    act(f"travel to {PIT}")
    assert hero.location == PIT
    act("attack the Bell Warden")
    fight(reopen=PIT)
    assert hero.quest_flags["chapter_one_complete"]
    resolve_pending_ability_choice_for_test(game, hero)
    for action in (f"travel to {VAULT}", f"travel to {SHRINE}", "talk to Caldus about the Bell Warden"):
        act(action)
        if hero.in_combat:
            fight()
    assert hero.location == SHRINE
    assert hero.quest_flags["caldus_warden_victory_reported"]
    gold = hero.gold
    reload()
    assert main_quest_step_id(hero.quest_flags) == "green_hand_quest_accepted"
    assert hero.quest_flags["chapter_one_complete"]
    assert hero.quest_flags["caldus_warden_victory_reported"]
    act("talk to Caldus about the Bell Warden")
    assert hero.gold == gold
    return game, hero