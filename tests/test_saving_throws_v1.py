"""Sprint 18 — saving throws and combat effects."""

from __future__ import annotations

import random

import pytest

from app.engine.character_creation import saving_throw_proficiencies
from app.engine.combat_effects import try_vault_hazard, VAULT_HAZARD_FLAG
from app.engine.models import CharacterState, MonsterState
from app.engine.saving_throws import SavingThrowRequest, perform_saving_throw, validate_saving_throw_request
from app.engine.service import GameEngine


def _hero(game: GameEngine, race: str = "human", cls: str = "fighter") -> CharacterState:
    return game.create_character(1, "Hero", race, cls, None)


def test_saving_throw_without_proficiency():
    game = GameEngine(random.Random(1))
    hero = _hero(game)
    req = SavingThrowRequest("dexterity", 12, "test", "unit")
    result = perform_saving_throw(game, hero, req)
    assert result.proficient is False
    assert result.proficiency_bonus == 0
    assert result.success == (result.total >= 12)


def test_saving_throw_with_proficiency():
    game = GameEngine(random.Random(2))
    hero = _hero(game, cls="fighter")
    assert "strength" in hero.saving_throw_proficiencies
    req = SavingThrowRequest("strength", 8, "test", "unit")
    result = perform_saving_throw(game, hero, req)
    assert result.proficient is True
    assert result.proficiency_bonus == 2


@pytest.mark.parametrize(
    ("cls", "expected"),
    [
        ("fighter", {"strength", "constitution"}),
        ("rogue", {"dexterity", "intelligence"}),
        ("cleric", {"wisdom", "charisma"}),
        ("wizard", {"intelligence", "wisdom"}),
    ],
)
def test_mvp_class_save_proficiencies(cls, expected):
    profs = set(saving_throw_proficiencies(cls))
    assert profs == expected


def test_advantage_uses_higher_die():
    game = GameEngine(random.Random(0))
    hero = _hero(game)
    rolls = iter([4, 18])

    def fake_randint(a, b):
        return next(rolls, 10)

    game.rng.randint = fake_randint
    req = SavingThrowRequest("dexterity", 15, "test", "adv", advantage=True)
    result = perform_saving_throw(game, hero, req)
    assert result.d20_roll == 18
    assert result.second_d20 == 4


def test_saving_throw_facts_keep_the_resolved_modifier_and_effect_sources():
    game = GameEngine(random.Random(0))
    hero = _hero(game, cls="cleric")
    hero.abilities["wisdom"] = 14
    hero.concentration_spell = "Bless"
    hero.concentration_effect = "bless"
    hero.concentration_bonus = 2
    rolls = iter([8, 16])
    result = perform_saving_throw(
        game,
        hero,
        SavingThrowRequest("wisdom", 20, "spell", "test_bless", advantage=True),
        roll_d20=lambda: next(rolls),
    )

    assert result.d20_roll == 16
    assert result.second_d20 == 8
    assert result.modifier == 6  # Wisdom +2, proficiency +2, Bless +2.
    assert result.total == 22
    facts = result.to_facts()
    assert facts["modifier"] == 6
    assert facts["modifier_breakdown"] == [
        {"source": "ability", "value": 2},
        {"source": "proficiency", "value": 2},
        {"source": "bless", "value": 2},
    ]

    from app.engine.saving_throws import format_saving_throw_lines
    from app.engine.turn_resolution import beat_saving_throw

    assert "Roll 16/8 (advantage) +6 total save modifier = 22" in format_saving_throw_lines(result)[1]
    beat = beat_saving_throw(facts)
    assert beat is not None
    assert beat["roll"]["modifier"] == 6
    assert beat["roll"]["second_d20"] == 8
    assert beat["roll"]["modifier_breakdown"] == facts["modifier_breakdown"]


def test_disadvantage_uses_lower_die():
    game = GameEngine(random.Random(0))
    hero = _hero(game)
    rolls = iter([18, 3])

    def fake_randint(a, b):
        return next(rolls, 10)

    game.rng.randint = fake_randint
    req = SavingThrowRequest("dexterity", 10, "test", "dis", disadvantage=True)
    result = perform_saving_throw(game, hero, req)
    assert result.d20_roll == 3


def test_dodge_grants_dexterity_save_advantage_until_next_turn_start():
    game = GameEngine(random.Random(0))
    hero = _hero(game)
    hero.dodging = True
    rolls = iter([4, 17])

    result = perform_saving_throw(
        game,
        hero,
        SavingThrowRequest("dexterity", 15, "trap", "dodge_advantage"),
        roll_d20=lambda: next(rolls),
    )

    assert result.d20_roll == 17
    assert result.second_d20 == 4
    assert result.advantage is True
    assert hero.dodging is True

    from app.engine.class_features import mark_player_turn_start

    mark_player_turn_start(hero)
    assert hero.dodging is False


def test_saving_throw_without_bless_keeps_advantage_and_disadvantage_distinct():
    from app.engine.turn_resolution import beat_saving_throw, finalize_turn_resolution
    from app.engine.models import TurnResult

    game = GameEngine(random.Random(0))
    hero = _hero(game, cls="fighter")
    hero.abilities["dexterity"] = 16
    assert hero.concentration_effect != "bless"

    adv_rolls = iter([7, 15])
    adv = perform_saving_throw(
        game,
        hero,
        SavingThrowRequest("dexterity", 12, "trap", "no_bless_adv", advantage=True),
        roll_d20=lambda: next(adv_rolls),
    )
    assert adv.d20_roll == 15
    assert adv.second_d20 == 7
    assert adv.modifier == 3  # Dex +3, no proficiency, no Bless.
    assert adv.modifier_breakdown[0] == ("ability", 3)
    assert "bless" not in {part[0] for part in adv.modifier_breakdown}
    adv_beat = beat_saving_throw(adv.to_facts())
    assert adv_beat is not None
    assert adv_beat["roll"]["modifier"] == 3
    assert adv_beat["roll"]["advantage"] is True
    assert "bless" not in {
        part["source"] for part in adv_beat["roll"]["modifier_breakdown"]
    }

    dis_rolls = iter([17, 4])
    dis = perform_saving_throw(
        game,
        hero,
        SavingThrowRequest("dexterity", 12, "trap", "no_bless_dis", disadvantage=True),
        roll_d20=lambda: next(dis_rolls),
    )
    assert dis.d20_roll == 4
    assert dis.second_d20 == 17
    assert dis.modifier == 3
    dis_beat = beat_saving_throw(dis.to_facts())
    assert dis_beat is not None
    assert dis_beat["roll"]["disadvantage"] is True
    assert dis_beat["roll"]["modifier"] == dis.modifier

    # Captured beat wins over the same save left in save_facts.
    game._begin_turn_resolution()
    game._record_resolution_beat(adv_beat)
    finalized = finalize_turn_resolution(
        TurnResult("look", ["ok"], True, save_facts={"save": adv.to_facts()}),
        game._resolution_beats,
        character=hero,
    )
    saves = [
        beat
        for beat in finalized.resolution["beats"]
        if beat.get("kind") == "saving_throw" and beat.get("source_id") == "no_bless_adv"
    ]
    assert len(saves) == 1
    assert saves[0]["roll"]["modifier"] == 3


def test_advantage_and_disadvantage_cancel():
    game = GameEngine(random.Random(0))
    hero = _hero(game)
    rolls = iter([20, 3])

    def fake_randint(a, b):
        return next(rolls, 10)

    game.rng.randint = fake_randint
    req = SavingThrowRequest("wisdom", 10, "test", "cancel", advantage=True, disadvantage=True)
    result = perform_saving_throw(game, hero, req)
    assert result.second_d20 is None
    assert result.d20_roll == 20


def test_halfling_lucky_once_on_natural_1():
    game = GameEngine(random.Random(0))
    hero = _hero(game, race="halfling")
    rolls = iter([1, 17])

    def fake_randint(a, b):
        return next(rolls, 12)

    game.rng.randint = fake_randint
    result = perform_saving_throw(
        game, hero, SavingThrowRequest("constitution", 8, "test", "lucky"),
    )
    assert result.d20_roll == 17
    assert "Halfling Lucky" in result.lucky_note


def test_natural_1_can_still_succeed():
    game = GameEngine(random.Random(0))
    hero = _hero(game, cls="fighter")
    hero.abilities["strength"] = 20
    rolls = iter([1])

    game.rng.randint = lambda a, b: 1
    result = perform_saving_throw(
        game, hero, SavingThrowRequest("strength", 8, "test", "nat1"),
    )
    assert result.natural_1
    assert result.success


def test_natural_20_can_still_fail():
    game = GameEngine(random.Random(0))
    hero = _hero(game)
    hero.abilities["wisdom"] = 8
    game.rng.randint = lambda a, b: 20
    result = perform_saving_throw(
        game, hero, SavingThrowRequest("wisdom", 25, "test", "nat20"),
    )
    assert result.natural_20
    assert not result.success


def test_invalid_dc_rejected():
    with pytest.raises(ValueError):
        validate_saving_throw_request(SavingThrowRequest("wisdom", 0, "x", "y"))
    with pytest.raises(ValueError):
        validate_saving_throw_request(SavingThrowRequest("wisdom", 99, "x", "y"))


def test_invalid_ability_rejected():
    with pytest.raises(ValueError):
        validate_saving_throw_request(SavingThrowRequest("luck", 10, "x", "y"))


def test_vault_hazard_explore_triggers_once():
    game = GameEngine(random.Random(42))
    hero = _hero(game)
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    out = try_vault_hazard(game, hero, "look around")
    assert out is not None
    events, facts = out
    assert any("Saving throw" in line for line in events)
    assert hero.quest_flags[VAULT_HAZARD_FLAG]
    assert try_vault_hazard(game, hero, "look around") is None


def test_ghoul_on_hit_triggers_con_save():
    from app.engine.encounters import build_monster

    game = GameEngine(random.Random(5))
    hero = _hero(game)
    monster = build_monster("normal", "ghoul")
    monster.attack_bonus = 30
    hero.armor_class = 10
    hero.hp = 30
    events, _ = game._enemy_turn(hero, monster)
    joined = " ".join(events)
    assert "hits you" in joined
    assert "Saving throw" in joined or "Constitution" in joined


def test_kobold_spell_save_on_hit():
    from app.engine.encounters import build_monster

    game = GameEngine(random.Random(6))
    hero = _hero(game)
    hero.hp = 40
    hero.armor_class = 10
    monster = build_monster("normal", "kobold")
    monster.attack_bonus = 25
    events, _ = game._enemy_turn(hero, monster)
    assert any("Saving throw" in e for e in events)
    assert any("spit" in e.lower() or "froth" in e.lower() for e in events)
