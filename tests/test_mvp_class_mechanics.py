"""MVP four-class mechanical gaps — Destroy Undead, cleric L2 spells, rogue sanity."""

from __future__ import annotations

import random

from app.engine.class_features import destroy_undead_applies, use_turn_undead
from app.engine.models import MonsterState
from app.engine.service import GameEngine, XP_THRESHOLD
from app.engine.spells import LEVEL_TWO_SPELL_LISTS, MODELED_SPELL_EFFECTS


def _cleric(level: int = 5, **kw) -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(101))
    hero = game.create_character(
        1,
        "Cleric",
        "dwarf",
        "cleric",
        {
            "strength": 10,
            "dexterity": 10,
            "constitution": 14,
            "intelligence": 10,
            "wisdom": 16,
            "charisma": 10,
        },
    )
    hero.level = level
    hero.divine_domain = "life"
    hero.channel_divinity_available = True
    hero.destroy_undead_available = level >= 5
    for k, v in kw.items():
        setattr(hero, k, v)
    return game, hero


def test_channel_divinity_gated_to_level_two():
    game, cleric = _cleric(level=1)
    cleric.channel_divinity_available = True
    cleric.in_combat = True
    shadow = MonsterState(
        name="Echo shadow",
        hp=16,
        max_hp=16,
        saving_throws={"wisdom": 0},
        template_key="shadow",
    )
    ok, lines, facts = use_turn_undead(game, cleric, shadow)
    assert not ok
    assert not facts
    assert any("level 2+" in line for line in lines)


def test_turn_undead_affects_crypt_shadow_at_level_two():
    game, cleric = _cleric(level=2)
    cleric.in_combat = True
    shadow = MonsterState(
        name="Echo shadow",
        hp=16,
        max_hp=16,
        saving_throws={"wisdom": -1},
        template_key="shadow",
    )
    game.rng.randint = lambda _a, _b: 1
    ok, lines, facts = use_turn_undead(game, cleric, shadow)
    assert ok and facts.get("turned")
    assert shadow.hp == 16
    assert not facts.get("destroyed")


def test_sacred_flame_doubles_vs_crypt_shadow_at_level_one():
    game, cleric = _cleric(level=1)
    cleric.channel_divinity_available = False
    cleric.in_combat = True
    cleric.combat_turn = "player"
    if "Sacred Flame" not in cleric.prepared_spells:
        cleric.prepared_spells = ["Sacred Flame", *list(cleric.prepared_spells or [])]
    shadow = MonsterState(
        name="Echo shadow",
        hp=40,
        max_hp=40,
        armor_class=12,
        saving_throws={"dexterity": -5},
        template_key="shadow",
    )
    game.rng.randint = lambda _a, _b: 1  # fail DEX save + roll 1 on d8
    result, monster = game.resolve_action(cleric, "cast Sacred Flame", shadow)
    assert result.state_changed
    effect = (result.spell_facts or {}).get("effect") or {}
    assert effect.get("vulnerability") == "radiant"
    assert effect.get("undead_vulnerability") is None
    assert effect.get("damage") == 2  # 1d8→1, shadow is vulnerable to radiant
    assert monster is not None
    assert monster.hp == 38
    assert any("vulnerable to radiant" in line for line in result.events)


def test_destroy_undead_flag_gates_destruction():
    game, cleric = _cleric(level=2)
    cleric.destroy_undead_available = False
    cleric.in_combat = True
    skel = MonsterState(
        name="Rattling skeleton",
        hp=13,
        max_hp=13,
        saving_throws={"wisdom": -1},
        template_key="skeleton",
    )
    game.rng.randint = lambda _a, _b: 1
    ok, lines, facts = use_turn_undead(game, cleric, skel)
    assert ok and facts.get("turned")
    assert skel.hp == 13
    assert not facts.get("destroyed")


def test_destroy_undead_destroys_skeleton_at_level_5():
    game, cleric = _cleric(level=5)
    cleric.in_combat = True
    skel = MonsterState(
        name="Rattling skeleton",
        hp=13,
        max_hp=13,
        saving_throws={"wisdom": -1},
        template_key="skeleton",
    )
    game.rng.randint = lambda _a, _b: 1
    ok, lines, facts = use_turn_undead(game, cleric, skel)
    assert ok and facts.get("destroyed")
    assert skel.hp == 0
    assert any("Destroy Undead" in line for line in lines)


def test_destroy_undead_destroys_shadow_at_level_5():
    game, cleric = _cleric(level=5)
    cleric.in_combat = True
    shadow = MonsterState(
        name="Echo shadow",
        hp=16,
        max_hp=16,
        saving_throws={"wisdom": -1},
        template_key="shadow",
    )
    game.rng.randint = lambda _a, _b: 1
    ok, lines, facts = use_turn_undead(game, cleric, shadow)
    assert ok and facts.get("destroyed")
    assert shadow.hp == 0
    assert destroy_undead_applies(cleric, "shadow")


def test_destroy_undead_turns_ghoul_not_destroy():
    game, cleric = _cleric(level=5)
    cleric.in_combat = True
    ghoul = MonsterState(
        name="Cellar ghoul",
        hp=22,
        max_hp=22,
        saving_throws={"wisdom": 0},
        template_key="ghoul",
    )
    game.rng.randint = lambda _a, _b: 1
    ok, _, facts = use_turn_undead(game, cleric, ghoul)
    assert ok and facts.get("turned")
    assert ghoul.hp == 22
    assert not destroy_undead_applies(cleric, "ghoul")


def test_destroy_undead_via_resolve_action_ends_combat():
    game, cleric = _cleric(level=5)
    cleric.in_combat = True
    skel = MonsterState(
        name="Rattling skeleton",
        hp=13,
        max_hp=13,
        saving_throws={"wisdom": -1},
        template_key="skeleton",
    )
    game.rng.randint = lambda _a, _b: 1
    result, monster = game.resolve_action(cleric, "turn undead", skel)
    assert result.state_changed
    assert result.combat_over
    assert monster is None


def test_cleric_level_three_learns_modeled_level_two_spells():
    for name in LEVEL_TWO_SPELL_LISTS["cleric"]:
        assert name in MODELED_SPELL_EFFECTS, name
    game, cleric = _cleric(level=2)
    cleric.prepared_spells = list(cleric.prepared_spells)
    cleric.spell_slots = {1: 4, 2: 2}
    cleric.max_spell_slots = {1: 4, 2: 2}
    cleric.xp = XP_THRESHOLD
    _, facts = game._level_up(cleric)
    assert cleric.level == 3
    new_spells = facts.get("new_spells") or []
    assert new_spells, "level 3 should add prepared spells"
    prepared = set(cleric.prepared_spells)
    assert prepared.intersection(LEVEL_TWO_SPELL_LISTS["cleric"]), (
        f"expected L2 cleric picks in preparation, got new={new_spells}"
    )


def test_prayer_of_healing_uses_second_level_slot():
    game, cleric = _cleric(level=3)
    cleric.hp = 8
    cleric.max_hp = 24
    cleric.spell_slots = {1: 4, 2: 2}
    cleric.in_combat = True
    cleric.combat_turn = "player"
    if "Prayer of Healing" not in cleric.prepared_spells:
        cleric.prepared_spells = list(cleric.prepared_spells) + ["Prayer of Healing"]
    game.rng.randint = lambda low, high: high
    before = cleric.spell_slots[2]
    result, _ = game.resolve_action(cleric, "cast Prayer of Healing", MonsterState())
    assert result.state_changed
    assert cleric.spell_slots[2] == before - 1
    assert cleric.hp > 8


def test_rogue_default_expertise_includes_stealth():
    game = GameEngine(random.Random(7))
    rogue = game.create_character(
        1,
        "Rogue",
        "human",
        "rogue",
        {"strength": 10, "dexterity": 16, "constitution": 12, "intelligence": 10, "wisdom": 10, "charisma": 10},
    )
    assert "Stealth" in rogue.expertise_skills
    assert "Stealth" in rogue.skill_proficiencies


def test_rogue_l1_hide_sets_up_sneak_attack():
    from app.engine.class_features import try_hide_in_combat
    from app.engine.equipment import set_equipped_weapon

    game = GameEngine(random.Random(88))
    rogue = game.create_character(
        1,
        "Rogue",
        "halfling",
        "rogue",
        {"strength": 10, "dexterity": 18, "constitution": 12, "intelligence": 10, "wisdom": 10, "charisma": 10},
    )
    set_equipped_weapon(rogue, "shortsword")
    rogue.in_combat = True
    rogue.combat_turn = "player"
    game.rng.randint = lambda low, high: high
    ok, _, hide_facts = try_hide_in_combat(game, rogue)
    assert ok and hide_facts.get("success")
    assert rogue.level == 1
    assert not hide_facts.get("cunning_action")
    monster = MonsterState(hp=50, max_hp=50, armor_class=5)
    _, facts1 = game.attack(rogue, monster)
    assert "sneak_attack" in facts1
    # second attack same turn should not sneak again
    rogue.combat_flags["hidden"] = True
    rogue.combat_flags["attack_advantage"] = True
    _, facts2 = game.attack(rogue, monster)
    assert "sneak_attack" not in facts2