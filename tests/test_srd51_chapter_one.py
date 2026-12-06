"""SRD 5.1 Chapter One data mapped onto existing spell, monster, and condition structures."""

from __future__ import annotations

import random

import pytest

from app.engine.character_creation import validate_spell_picks
from app.engine.combat_positioning import monster_profile
from app.engine.conditions import (
    SRD_CONDITION_RULES,
    apply_monster_condition,
    apply_player_condition,
    attacks_against_player_have_advantage,
    clear_condition,
    monster_attacks_with_disadvantage,
    monster_grants_advantage_to_attackers,
    player_attacks_with_disadvantage_from_conditions,
)
from app.engine.encounters import MONSTERS, SRD_UNMAPPED_MONSTER_TRAITS, build_monster
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from app.engine.spells import (
    CLASS_SPELL_LISTS,
    LEVEL_ONE_NONCASTERS,
    MODELED_SPELL_EFFECTS,
    SPELL_UNMAPPED_RIDERS,
)
from tests.test_spells import begin_combat, create_hero, force_high_rolls


# Spell lists copied from SRD_CC_v5.1.pdf class spell lists (cantrips and 1st level only).
SRD_CLERIC_CANTRIPS = (
    "Guidance", "Light", "Mending", "Resistance", "Sacred Flame", "Spare the Dying", "Thaumaturgy",
)
SRD_CLERIC_LEVEL_ONE = (
    "Bane", "Bless", "Command", "Create or Destroy Water", "Cure Wounds", "Detect Evil and Good",
    "Detect Magic", "Detect Poison and Disease", "Guiding Bolt", "Healing Word", "Inflict Wounds",
    "Protection from Evil and Good", "Purify Food and Drink", "Sanctuary", "Shield of Faith",
)
SRD_WIZARD_CANTRIPS = (
    "Acid Splash", "Chill Touch", "Dancing Lights", "Fire Bolt", "Light", "Mage Hand", "Mending",
    "Message", "Minor Illusion", "Poison Spray", "Prestidigitation", "Ray of Frost", "Shocking Grasp",
    "True Strike",
)
SRD_WIZARD_LEVEL_ONE = (
    "Alarm", "Burning Hands", "Charm Person", "Color Spray", "Comprehend Languages", "Detect Magic",
    "Disguise Self", "Expeditious Retreat", "False Life", "Feather Fall", "Find Familiar",
    "Floating Disk", "Fog Cloud", "Grease", "Hideous Laughter", "Identify", "Illusory Script",
    "Jump", "Longstrider", "Mage Armor", "Magic Missile", "Protection from Evil and Good", "Shield",
    "Silent Image", "Sleep", "Thunderwave", "Unseen Servant",
)


def test_srd_cleric_and_wizard_lists_match_the_engine_catalog():
    assert CLASS_SPELL_LISTS["cleric"][0] == SRD_CLERIC_CANTRIPS
    assert CLASS_SPELL_LISTS["cleric"][1] == SRD_CLERIC_LEVEL_ONE
    assert CLASS_SPELL_LISTS["wizard"][0] == SRD_WIZARD_CANTRIPS
    assert CLASS_SPELL_LISTS["wizard"][1] == SRD_WIZARD_LEVEL_ONE


def test_fighter_and_rogue_have_no_level_one_spell_list():
    assert LEVEL_ONE_NONCASTERS == frozenset({"fighter", "rogue"})
    assert "fighter" not in CLASS_SPELL_LISTS
    assert "rogue" not in CLASS_SPELL_LISTS
    for character_class in LEVEL_ONE_NONCASTERS:
        with pytest.raises(ValueError, match="does not learn spells"):
            validate_spell_picks(character_class, ["Fire Bolt"], ["Magic Missile"])


def test_wizard_combat_cantrips_use_srd_dice_and_flag_unmapped_riders():
    assert MODELED_SPELL_EFFECTS["Acid Splash"] == ("save_damage", "1d6", "dexterity", "none")
    assert MODELED_SPELL_EFFECTS["Poison Spray"] == ("save_damage", "1d12", "constitution", "none")
    assert MODELED_SPELL_EFFECTS["Ray of Frost"] == ("spell_attack", "1d8", None, None)
    assert MODELED_SPELL_EFFECTS["Chill Touch"] == ("spell_attack", "1d8", None, None)
    assert MODELED_SPELL_EFFECTS["Shocking Grasp"] == ("spell_attack", "1d8", None, None)
    assert "True Strike" not in MODELED_SPELL_EFFECTS
    assert "True Strike" in SPELL_UNMAPPED_RIDERS
    assert "speed" in SPELL_UNMAPPED_RIDERS["Ray of Frost"][0]


def test_unmodeled_cleric_and_wizard_level_one_spells_stay_off_the_resolver():
    modeled_level_one = {
        "Bless", "Cure Wounds", "Guiding Bolt", "Healing Word", "Inflict Wounds",
        "Shield of Faith", "Burning Hands", "Mage Armor", "Magic Missile", "Shield", "Sleep",
        "Thunderwave",
    }
    # Sanctuary is a separate in-progress slice; this mapping does not require it.
    for name in SRD_CLERIC_LEVEL_ONE + SRD_WIZARD_LEVEL_ONE:
        if name == "Sanctuary":
            continue
        if name in modeled_level_one:
            assert name in MODELED_SPELL_EFFECTS
        else:
            assert name not in MODELED_SPELL_EFFECTS


def _fail_save_max_damage(game: GameEngine) -> None:
    def randint(lower: int, upper: int) -> int:
        return 1 if upper == 20 else upper

    game.rng.randint = randint


def test_poison_spray_deals_srd_damage_on_a_failed_save():
    game = GameEngine(random.Random(1))
    _fail_save_max_damage(game)
    hero = create_hero("wizard", intelligence=16)
    hero.known_spells.append("Poison Spray")
    monster = MonsterState(name="Goblin scout", hp=40, max_hp=40, armor_class=10, saving_throws={"constitution": 0})
    begin_combat(hero)
    hero.combat_distance_ft = 10
    result, _ = game.resolve_action(hero, "cast Poison Spray at goblin", monster)
    assert result.state_changed
    assert result.spell_facts["effect"]["damage"] == 12
    assert monster.hp == 28
    assert result.spell_facts["slot_consumed"] is False


def test_guiding_bolt_rolls_four_d6():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("cleric", wisdom=16)
    hero.prepared_spells.append("Guiding Bolt")
    monster = MonsterState(name="Goblin scout", hp=80, max_hp=80, armor_class=10)
    begin_combat(hero)
    result, _ = game.resolve_action(hero, "cast Guiding Bolt at goblin", monster)
    assert result.state_changed
    # Natural 20 doubles 4d6 into 8d6, all sixes.
    assert result.spell_facts["effect"]["damage"] == 48
    assert monster.hp == 32


def test_chapter_one_monster_stats_follow_srd_fields_the_template_has():
    goblin = build_monster("normal", "goblin")
    assert goblin.hp == 7
    assert goblin.armor_class == 15
    assert goblin.attack_bonus == 4
    assert goblin.damage == "1d6+2"
    assert goblin.saving_throws["dexterity"] == 2
    assert goblin.saving_throws["wisdom"] == -1
    profile = monster_profile("goblin")
    assert profile.speed_ft == 30
    assert profile.preferred_melee is True
    assert profile.ranged_normal_ft == 80
    assert profile.ranged_long_ft == 320

    bandit = MONSTERS["bandit"]
    assert (bandit.hp, bandit.armor_class, bandit.attack_bonus, bandit.damage_dice, bandit.damage_bonus) == (
        11, 12, 3, "1d6", 1,
    )
    shadow = build_monster("normal", "shadow")
    assert shadow.hp == 16
    assert shadow.armor_class == 12
    assert shadow.damage == "2d6+2"
    assert shadow.saving_throws["dexterity"] == 2
    assert shadow.saving_throws["wisdom"] == 0
    assert "bell_warden" in SRD_UNMAPPED_MONSTER_TRAITS
    assert "Nimble Escape" in SRD_UNMAPPED_MONSTER_TRAITS["goblin"][0]


def test_goblin_shoots_when_it_cannot_reach_melee():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 30
    monster = build_monster("normal", "goblin")
    events, _ = game._enemy_turn(hero, monster)
    assert any("ranged" in line.casefold() for line in events)


def test_frightened_blinded_and_poisoned_use_existing_attack_hooks():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    apply_player_condition(hero, "frightened", "srd-test", applied_at_round=1)
    # No creature in sight matches this source — frightened is not a blanket penalty.
    assert not player_attacks_with_disadvantage_from_conditions(hero)
    assert not attacks_against_player_have_advantage(hero)
    assert clear_condition(hero, "frightened")
    assert not player_attacks_with_disadvantage_from_conditions(hero)

    apply_player_condition(hero, "blinded", "srd-test", applied_at_round=1)
    assert player_attacks_with_disadvantage_from_conditions(hero)
    assert attacks_against_player_have_advantage(hero)
    clear_condition(hero, "blinded")

    apply_player_condition(hero, "poisoned", "srd-test", applied_at_round=1)
    assert player_attacks_with_disadvantage_from_conditions(hero)
    clear_condition(hero, "poisoned")

    apply_player_condition(hero, "charmed", "srd-test", applied_at_round=1)
    assert not player_attacks_with_disadvantage_from_conditions(hero)
    assert SRD_CONDITION_RULES["charmed"]["unmapped"]

    monster = MonsterState(name="Goblin scout", hp=7, max_hp=7, armor_class=15)
    apply_monster_condition(monster, "poisoned", "srd-test", applied_at_round=1)
    assert monster_attacks_with_disadvantage(monster)
    apply_monster_condition(monster, "blinded", "srd-test", applied_at_round=1)
    assert monster_grants_advantage_to_attackers(monster)
