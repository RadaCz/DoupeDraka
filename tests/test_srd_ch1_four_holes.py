"""Chapter One SRD holes: utility cantrips, bandit crossbow, shadow Strength Drain, class hit dice."""

from __future__ import annotations

import random

import pytest

from app.engine.character_creation import default_spell_picks
from app.engine.combat_positioning import monster_profile
from app.engine.encounters import SRD_UNMAPPED_MONSTER_TRAITS, build_monster
from app.engine.service import GameEngine
from app.engine.spells import MODELED_SPELL_EFFECTS, SPELL_UNMAPPED_RIDERS
from tests.test_spells import create_hero


def _queue(values: list[int]):
    pending = list(values)

    def randint(_low: int, _high: int) -> int:
        if not pending:
            raise AssertionError("dice queue ran out")
        return pending.pop(0)

    return randint


def test_default_cleric_and_wizard_cantrips_are_modeled():
    for character_class in ("cleric", "wizard"):
        cantrips, _level_one = default_spell_picks(character_class)
        assert len(cantrips) == 3
        for name in cantrips:
            assert name in MODELED_SPELL_EFFECTS


def test_guidance_adds_its_die_to_the_next_skill_check_then_ends():
    game = GameEngine(random.Random(1))
    hero = create_hero("cleric", wisdom=14)
    game.rng.randint = _queue([4, 10, 10])
    result, _ = game.resolve_action(hero, "cast Guidance", None)
    assert result.state_changed
    assert "not yet modeled" not in " ".join(result.events).casefold()
    assert hero.concentration_effect == "guidance"
    assert hero.concentration_bonus == 4
    modifier = game.skill_modifier(hero, "Perception")
    check, _success, note = game.skill_check(hero, "Perception", 30)
    assert check.total == 10 + modifier + 4
    assert "Guidance +4" in note
    assert hero.concentration_spell == ""
    follow, _, follow_note = game.skill_check(hero, "Perception", 30)
    assert follow.total == 10 + modifier
    assert "Guidance" not in follow_note
    assert "rolled when cast" in SPELL_UNMAPPED_RIDERS["Guidance"][0]


def test_spare_the_dying_does_nothing_while_you_are_standing():
    game = GameEngine(random.Random(1))
    hero = create_hero("cleric")
    before = hero.hp
    result, _ = game.resolve_action(hero, "cast Spare the Dying", None)
    assert not result.state_changed
    assert hero.hp == before
    text = " ".join(result.events).casefold()
    assert "not yet modeled" not in text
    assert "0 hit points" in text
    assert result.spell_facts["effect"]["stabilized"] is False
    assert "death-save" in SPELL_UNMAPPED_RIDERS["Spare the Dying"][0]


def test_light_grants_advantage_on_the_next_perception_check():
    game = GameEngine(random.Random(1))
    hero = create_hero("wizard")
    assert "Light" in hero.known_spells
    result, _ = game.resolve_action(hero, "cast Light", None)
    assert result.state_changed
    assert "not yet modeled" not in " ".join(result.events).casefold()
    assert hero.quest_flags.get("light_perception_ready") is True
    game.rng.randint = _queue([1, 20])
    modifier = game.skill_modifier(hero, "Perception")
    check, _success, note = game.skill_check(hero, "Perception", 30)
    assert check.total == 20 + modifier
    assert "Light" in note
    assert "light_perception_ready" not in hero.quest_flags
    assert "Perception" in SPELL_UNMAPPED_RIDERS["Light"][0]


def test_mage_hand_grants_advantage_on_the_next_dexterity_check():
    game = GameEngine(random.Random(1))
    hero = create_hero("wizard")
    result, _ = game.resolve_action(hero, "cast Mage Hand", None)
    assert result.state_changed
    assert "not yet modeled" not in " ".join(result.events).casefold()
    game.rng.randint = _queue([2, 18])
    modifier = game.skill_modifier(hero, "Dexterity")
    check, _success, note = game.skill_check(hero, "Dexterity", 30)
    assert check.total == 18 + modifier
    assert "Mage Hand" in note
    assert "mage_hand_ready" not in hero.quest_flags


def test_bandit_crossbow_and_scimitar_use_separate_damage():
    profile = monster_profile("bandit")
    assert profile.preferred_melee is True
    assert (profile.ranged_normal_ft, profile.ranged_long_ft) == (80, 320)
    assert (profile.ranged_damage_dice, profile.ranged_damage_bonus) == ("1d8", 1)
    assert monster_profile("goblin").ranged_damage_dice == ""
    assert any("70" in note for note in SRD_UNMAPPED_MONSTER_TRAITS["bandit"])
    assert not any("one damage profile" in note for note in SRD_UNMAPPED_MONSTER_TRAITS["bandit"])

    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 30
    hero.armor_class = 5
    hero.hp = 40
    game.rng.randint = _queue([15, 8])
    bandit = build_monster("normal", "bandit")
    events, _facts = game._enemy_turn(hero, bandit)
    assert any("ranged" in line.casefold() for line in events)
    assert hero.hp == 31  # 1d8 max 8 + 1

    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 5
    hero.hp = 40
    game.rng.randint = _queue([15, 6])
    events, _facts = game._enemy_turn(hero, bandit)
    assert not any("ranged" in line.casefold() for line in events)
    assert hero.hp == 33  # scimitar 1d6 max 6 + 1


def test_goblin_ranged_attack_still_uses_the_shared_damage_profile():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 30
    hero.armor_class = 5
    hero.hp = 40
    game.rng.randint = _queue([15, 6])
    events, _facts = game._enemy_turn(hero, build_monster("normal", "goblin"))
    assert any("ranged" in line.casefold() for line in events)
    assert hero.hp == 32  # shortbow matches scimitar: 6 + 2


def test_shadow_hit_drains_strength_until_a_short_rest():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.abilities["strength"] = 12
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 5
    hero.armor_class = 5
    hero.hp = 40
    game.rng.randint = _queue([15, 3, 4, 2])
    events, _facts = game._enemy_turn(hero, build_monster("normal", "shadow"))
    assert any("Strength Drain" in line for line in events)
    assert hero.abilities["strength"] == 10
    assert hero.ability_drain["strength"] == 2
    assert hero.hp == 31  # 3 + 4 + 2 necrotic, still standing

    hero.in_combat = False
    game.rng.randint = _queue([10])
    rest, _monster = game.resolve_action(hero, "short rest", None)
    assert rest.state_changed
    assert rest.rest_facts["hit_die"] == 10
    assert hero.abilities["strength"] == 12
    assert hero.ability_drain == {}
    assert any("strength returns to 12" in line for line in rest.events)


def test_shadow_strength_zero_uses_the_existing_defeat():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.abilities["strength"] = 1
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 5
    hero.armor_class = 5
    hero.hp = 30
    game.rng.randint = _queue([15, 1, 1, 4])
    events, _facts = game._enemy_turn(hero, build_monster("normal", "shadow"))
    text = " ".join(events)
    assert "kills you" in text
    assert "Whispering Cellar" in text
    assert hero.abilities["strength"] == 0
    assert hero.ability_drain["strength"] == 1
    assert hero.hp == 1
    assert hero.in_combat is False
    assert any("spawn" in note.casefold() for note in SRD_UNMAPPED_MONSTER_TRAITS["shadow"])


@pytest.mark.parametrize(
    ("character_class", "hit_die"),
    [("fighter", 10), ("rogue", 8), ("cleric", 8), ("wizard", 6)],
)
def test_short_rest_heals_with_the_class_hit_die(character_class: str, hit_die: int):
    """One die per short rest, not an SRD hit-die pool. Healing is at least 0."""
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Hero", "human", character_class)
    hero.abilities["constitution"] = 14
    hero.max_hp = 80
    hero.hp = 10
    game.rng.randint = _queue([hit_die])
    result, _monster = game.resolve_action(hero, "short rest", None)
    assert result.rest_facts["hit_die"] == hit_die
    assert result.rest_facts["hp_restored"] == hit_die + 2
    assert hero.hp == 10 + hit_die + 2
    assert any(f"1d{hit_die}" in line for line in result.events)
