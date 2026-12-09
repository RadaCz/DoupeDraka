"""Deterministic Magic Weapon attack/damage arithmetic — engine authority proof.

Independent of the Rogue Mini App E2E: fixed dice, independently computed totals,
real HP change, and matching resolution beats. Sneak Attack stays a separate damage beat.
"""

from __future__ import annotations

import random

from app.engine.class_features import mark_player_turn_start, sneak_attack_dice
from app.engine.combat_positioning import ensure_encounter_distance
from app.engine.encounters import build_monster
from app.engine.equipment import (
    GREEN_SHARD_LABEL,
    attack_modifier,
    damage_modifier,
    equipped_weapon,
    item_attack_bonus,
    item_damage_bonus,
    proficiency_bonus,
    sync_item_instances,
)
from app.engine.item_crafting import REAGENT_LABEL
from app.engine.service import GameEngine


def _queue(values: list[int]):
    pending = list(values)

    def randint(_low: int, _high: int) -> int:
        if not pending:
            raise AssertionError("dice queue ran out")
        return pending.pop(0)

    return randint


def test_magic_weapon_attack_and_damage_arithmetic_matches_hp_and_beats():
    """Rogue shortsword + Magic Weapon +1: attack total, damage, HP, and beats agree."""
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Reed", "human", "rogue")

    # Independently computed from ability scores — not from the attack result.
    dexterity = int(hero.abilities["dexterity"])
    dex_mod = (dexterity - 10) // 2
    prof = proficiency_bonus(hero.level)
    magic_weapon_attack = 1
    magic_weapon_damage = 1
    expected_attack_modifier = dex_mod + prof + magic_weapon_attack
    expected_damage_modifier = dex_mod + magic_weapon_damage

    assert dexterity == 16
    assert dex_mod == 3
    assert prof == 2
    assert expected_attack_modifier == 6
    assert expected_damage_modifier == 4

    hero.inventory.extend([GREEN_SHARD_LABEL, REAGENT_LABEL])
    sync_item_instances(hero)
    imbued, _ = game.resolve_action(hero, "imbue the shortsword with magic weapon", None)
    assert imbued.state_changed
    assert item_attack_bonus(hero) == magic_weapon_attack
    assert item_damage_bonus(hero) == magic_weapon_damage

    weapon = equipped_weapon(hero)
    assert weapon.key == "shortsword"
    assert weapon.damage == "1d6"
    assert weapon.finesse
    assert attack_modifier(hero, weapon) == dex_mod + prof
    assert damage_modifier(hero, weapon) == dex_mod

    monster = build_monster("normal", "goblin")
    monster.hp = 40
    monster.max_hp = 40
    start_hp = monster.hp

    # Hidden → advantage (two d20) and Sneak Attack eligibility.
    # Queue: adv d20a=10, adv d20b=15 (keep 15), weapon 1d6=4, sneak 1d6=5.
    natural = 15
    weapon_face = 4
    sneak_face = 5
    game.rng.randint = _queue([10, natural, weapon_face, sneak_face])

    hero.location = "The Goblin Market"
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_flags["hidden"] = True
    mark_player_turn_start(hero)
    ensure_encounter_distance(hero, "goblin")

    expected_attack_total = natural + expected_attack_modifier
    expected_weapon_damage = weapon_face + expected_damage_modifier
    expected_sneak = sneak_face
    assert expected_attack_total == 21
    assert expected_weapon_damage == 8
    assert expected_sneak == 5
    assert expected_attack_total >= monster.armor_class

    result, still = game.resolve_action(hero, "attack Goblin", monster)
    assert result.state_changed
    assert still is not None or monster.hp <= 0

    beats = list((result.resolution or {}).get("beats") or [])
    attack_beats = [b for b in beats if b.get("kind") == "attack" and b.get("actor") == "hero"]
    sneak_beats = [
        b
        for b in beats
        if b.get("kind") == "damage" and b.get("source") == "sneak_attack"
    ]
    assert len(attack_beats) == 1
    assert len(sneak_beats) == 1
    attack = attack_beats[0]
    sneak = sneak_beats[0]

    assert attack["outcome"] == "hit"
    assert attack["target_ac"] == monster.armor_class
    assert attack["item_attack_bonus"] == magic_weapon_attack
    assert attack["item_damage_bonus"] == magic_weapon_damage
    assert str(attack.get("item_damage_name") or "").casefold() == "magic weapon"

    roll = attack["attack_roll"]
    assert roll["natural"] == natural
    assert roll["modifier"] == expected_attack_modifier
    assert roll["total"] == expected_attack_total
    assert roll["total"] == natural + roll["modifier"]

    damage = attack["damage"]
    assert damage["dice"] == "1d6"
    assert damage["rolls"] == [weapon_face]
    assert damage["modifier"] == expected_damage_modifier
    assert damage["total"] == expected_weapon_damage
    assert damage["total"] == sum(damage["rolls"]) + damage["modifier"]

    # Weapon damage applied first — beat snapshot is after that hit, before Sneak Attack.
    assert attack["enemy"]["hp_current"] == start_hp - expected_weapon_damage
    assert attack["enemy"]["hp_max"] == start_hp

    assert sneak["damage"] == expected_sneak
    assert sneak["damage_rolled"] == expected_sneak
    assert sneak["roll"]["dice"] == sneak_attack_dice(hero.level)
    assert sneak["roll"]["rolls"] == [sneak_face]
    assert sneak["roll"]["modifier"] == 0
    assert sneak["roll"]["total"] == expected_sneak
    assert sneak["enemy"]["hp_current"] == start_hp - expected_weapon_damage - expected_sneak

    assert monster.hp == start_hp - expected_weapon_damage - expected_sneak
    assert monster.hp == 27

    # Sneak Attack must not be folded into the weapon attack beat.
    assert "sneak" not in str(attack.get("damage") or {}).casefold()
    assert sneak is not attack
