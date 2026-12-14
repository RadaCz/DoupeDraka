"""SRD attack conditions: prone distance, frightened line of sight, radiant vulnerability.

L1 rogue Hide deviations from the SRD are asserted here so they stay intentional.
"""

from __future__ import annotations

import random

from app.engine.class_features import attack_advantage_roll, try_hide_in_combat
from app.engine.conditions import (
    apply_monster_condition,
    apply_player_condition,
    monster_attacks_with_disadvantage,
    player_attacks_with_disadvantage_from_conditions,
    player_frightened_attack_disadvantage,
    player_dodge_active,
    strike_modifiers_against_player,
)
from app.engine.encounters import MONSTERS, apply_damage_type_modifiers
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from tests.test_mvp_class_mechanics import _cleric
from tests.test_spells import create_hero


def _goblin() -> MonsterState:
    return MonsterState(
        name="Goblin scout",
        hp=20,
        max_hp=20,
        armor_class=12,
        attack_bonus=4,
        template_key="goblin",
    )


def test_prone_is_distance_based_for_attacks_against_and_disadvantages_own_rolls():
    game = GameEngine(random.Random(3))
    hero = create_hero("fighter", strength=16)
    hero.in_combat = True
    hero.combat_distance_ft = 5
    foe = _goblin()
    apply_monster_condition(foe, "prone", "shove", applied_at_round=1)

    assert not monster_attacks_with_disadvantage(foe)
    melee, _, melee_note = attack_advantage_roll(game, hero, 5, monster=foe)
    assert melee.dice == "2d20"
    assert "advantage" in melee_note
    assert "disadvantage" not in melee_note

    hero.combat_distance_ft = 30
    ranged, _, ranged_note = attack_advantage_roll(game, hero, 5, monster=foe)
    assert ranged.dice == "2d20"
    assert "disadvantage" in ranged_note

    apply_player_condition(hero, "prone", "shove", applied_at_round=1)
    assert not player_attacks_with_disadvantage_from_conditions(hero)
    own, _, own_note = attack_advantage_roll(game, hero, 5, monster=_goblin())
    assert "disadvantage" in own_note

    hero.combat_distance_ft = 5
    close_adv, close_dis = strike_modifiers_against_player(hero, _goblin())
    assert close_adv and not close_dis
    hero.combat_distance_ft = 40
    far_adv, far_dis = strike_modifiers_against_player(hero, _goblin())
    assert far_dis and not far_adv


def test_frightened_attack_disadvantage_requires_a_visible_source():
    game = GameEngine(random.Random(4))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_distance_ft = 5
    foe = _goblin()

    apply_player_condition(hero, "frightened", "srd-test", applied_at_round=1)
    assert not player_frightened_attack_disadvantage(hero, foe)
    absent, _, absent_note = attack_advantage_roll(game, hero, 4, monster=foe)
    assert absent.dice == "1d20"
    assert "disadvantage" not in absent_note

    hero.conditions.clear()
    apply_player_condition(hero, "frightened", "goblin", applied_at_round=1)
    assert player_frightened_attack_disadvantage(hero, foe)
    seen, _, seen_note = attack_advantage_roll(game, hero, 4, monster=foe)
    assert seen.dice == "2d20"
    assert "disadvantage" in seen_note

    apply_player_condition(hero, "blinded", "dust", applied_at_round=1)
    assert not player_frightened_attack_disadvantage(hero, foe)
    hero.conditions.clear()

    monster = _goblin()
    apply_monster_condition(monster, "frightened", "player", applied_at_round=1)
    assert not monster_attacks_with_disadvantage(monster)
    adv, disadv = strike_modifiers_against_player(hero, monster)
    assert disadv and not adv
    hero.invisible = True
    _, hidden_dis = strike_modifiers_against_player(hero, monster)
    assert hidden_dis
    monster.conditions.clear()
    apply_monster_condition(monster, "frightened", "distant-wraith", applied_at_round=1)
    hero.invisible = False
    far_adv, far_dis = strike_modifiers_against_player(hero, monster)
    assert not far_adv and not far_dis


def test_dodge_disadvantages_only_attackers_the_hero_can_see():
    hero = create_hero("fighter")
    hero.dodging = True
    foe = _goblin()

    advantage, disadvantage = strike_modifiers_against_player(hero, foe)
    assert not advantage and disadvantage
    assert hero.dodging

    apply_player_condition(hero, "blinded", "dust", applied_at_round=1)
    advantage, disadvantage = strike_modifiers_against_player(hero, foe)
    assert advantage and not disadvantage  # Blindness grants the attacker advantage.
    assert hero.dodging  # Blindness hides the attacker; it does not end Dodge itself.

    hero.conditions.clear()
    apply_monster_condition(foe, "invisible", "spell", applied_at_round=1)
    advantage, disadvantage = strike_modifiers_against_player(hero, foe)
    assert not advantage and not disadvantage
    assert hero.dodging


def test_dodge_ends_when_incapacitated_or_speed_reaches_zero():
    hero = create_hero("fighter")
    hero.dodging = True
    apply_player_condition(hero, "grappled", "ghoul", applied_at_round=1)
    assert not player_dodge_active(hero)
    assert hero.dodging is False

    hero.conditions.clear()
    hero.dodging = True
    apply_player_condition(hero, "incapacitated", "stun", applied_at_round=1)
    assert hero.dodging is False

    hero.conditions.clear()
    hero.dodging = True
    hero.speed = 0
    assert not player_dodge_active(hero)
    assert hero.dodging is False


def test_sacred_flame_does_not_double_against_undead_without_radiant_vulnerability():
    assert MONSTERS["shadow"].damage_vulnerabilities == ("radiant",)
    assert MONSTERS["skeleton"].damage_vulnerabilities == ()
    assert MONSTERS["ghoul"].damage_vulnerabilities == ()

    game, cleric = _cleric(level=1)
    cleric.in_combat = True
    cleric.combat_turn = "player"
    if "Sacred Flame" not in cleric.prepared_spells:
        cleric.prepared_spells = ["Sacred Flame", *list(cleric.prepared_spells or [])]
    skeleton = MonsterState(
        name="Rattling skeleton",
        hp=40,
        max_hp=40,
        armor_class=13,
        saving_throws={"dexterity": -5},
        template_key="skeleton",
    )
    game.rng.randint = lambda _a, _b: 1
    result, monster = game.resolve_action(cleric, "cast Sacred Flame", skeleton)
    effect = (result.spell_facts or {}).get("effect") or {}
    assert effect.get("vulnerability") is None
    assert effect.get("damage") == 1
    assert monster is not None and monster.hp == 39
    assert not any("vulnerable" in line for line in result.events)

    doubled, lines, extras = apply_damage_type_modifiers(skeleton, 4, "radiant")
    assert doubled == 4 and lines == [] and "vulnerability" not in extras


def test_l1_rogue_hide_bonus_action_is_intentional_homebrew():
    """SRD Hide is an action until Cunning Action. L1 bonus-action Hide is homebrew.

    Success threshold is Stealth >= 12, not opposed Perception. A failed Hide
    sets attack_disadvantage and does not apply prone or frightened.
    """
    game = GameEngine(random.Random(5))
    rogue = game.create_character(
        1,
        "Rogue",
        "human",
        "rogue",
        {"strength": 10, "dexterity": 16, "constitution": 12, "intelligence": 10, "wisdom": 10, "charisma": 10},
    )
    rogue.in_combat = True
    rogue.combat_turn = "player"
    game.rng.randint = lambda _low, high: high
    ok, lines, facts = try_hide_in_combat(game, rogue)
    assert ok and facts["success"] and not facts["cunning_action"]
    assert rogue.combat_flags.get("bonus_action_used") is True
    assert not rogue.combat_flags.get("action_used")
    assert any(line.startswith("Hide") for line in lines)
    assert "prone" not in {c.get("condition_id") for c in rogue.conditions}
    assert "frightened" not in {c.get("condition_id") for c in rogue.conditions}

    exposed = game.create_character(
        2,
        "Exposed",
        "human",
        "rogue",
        {"strength": 10, "dexterity": 10, "constitution": 10, "intelligence": 10, "wisdom": 10, "charisma": 10},
    )
    exposed.in_combat = True
    exposed.level = 1
    game.rng.randint = lambda _low, _high: 1
    ok_fail, fail_lines, fail_facts = try_hide_in_combat(game, exposed)
    assert ok_fail and fail_facts["success"] is False
    assert exposed.combat_flags.get("attack_disadvantage") is True
    assert not exposed.combat_flags.get("hidden")
    assert any("fail to find cover" in line for line in fail_lines)
