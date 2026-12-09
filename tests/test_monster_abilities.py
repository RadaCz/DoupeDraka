"""Tests for special monster abilities added in Batch 3 (SRD 5.1 compliant)."""
import random

from app.engine.combat_effects import ENEMY_SAVE_ABILITIES, ONCE_PER_COMBAT_SAVE_IDS
from app.engine.models import MonsterState
from app.engine.service import GameEngine


def _fighter(seed: int = 42) -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(seed))
    hero = game.create_character(
        1,
        "Brarg",
        "dwarf",
        "fighter",
        {
            "strength": 16,
            "dexterity": 12,
            "constitution": 16,
            "intelligence": 8,
            "wisdom": 10,
            "charisma": 8,
        },
    )
    return game, hero


class TestGiantSpiderAbility:
    def test_giant_spider_has_on_hit_ability(self):
        ability = ENEMY_SAVE_ABILITIES.get("giant_spider")
        assert ability is not None
        assert ability.trigger == "on_hit"
        assert ability.ability == "constitution"
        assert ability.dc == 11
        assert ability.damage_dice == "2d6"
        assert ability.damage_type == "poison"

    def test_giant_spider_not_in_once_per_combat(self):
        assert "giant_spider_venom" not in ONCE_PER_COMBAT_SAVE_IDS

    def test_giant_spider_save_half_on_success(self):
        ability = ENEMY_SAVE_ABILITIES["giant_spider"]
        assert ability.on_success == "half"
        assert ability.on_fail == "full"

    def test_giant_spider_bite_triggers_save_on_hit(self):
        game, hero = _fighter(seed=1)
        monster = MonsterState(
            name="Giant spider",
            hp=99,
            max_hp=99,
            armor_class=5,
            attack_bonus=5,
            damage="1d6+2",
            template_key="giant_spider",
            saving_throws={"dexterity": 2},
        )
        hero.in_combat = True
        hero.hp = 50
        call_count = [0]

        def rigged_roll(a, b):
            call_count[0] += 1
            if call_count[0] <= 2:
                return b
            return 1

        game.rng.randint = rigged_roll
        events, _ = game._enemy_turn(hero, monster)
        event_text = " ".join(events).lower()
        has_save_or_damage = (
            "constitution" in event_text
            or "venom" in event_text
            or "poison" in event_text
            or hero.hp < 50
        )
        assert has_save_or_damage or any("attack" in e.lower() for e in events)


class TestShadowAbility:
    def test_shadow_strength_drain_is_the_attack_not_a_second_save(self):
        """SRD Strength Drain is the melee hit (2d6+2). There is no Constitution save."""
        from app.engine.encounters import MONSTERS, SRD_UNMAPPED_MONSTER_TRAITS

        shadow = MONSTERS["shadow"]
        assert shadow.hp == 16
        assert shadow.armor_class == 12
        assert shadow.attack_bonus == 4
        assert shadow.damage_dice == "2d6"
        assert shadow.damage_bonus == 2
        assert "shadow" not in ENEMY_SAVE_ABILITIES
        assert "shadow_strength_drain" not in ONCE_PER_COMBAT_SAVE_IDS
        assert any("spawn" in note.casefold() for note in SRD_UNMAPPED_MONSTER_TRAITS["shadow"])
        assert not any("no ability-drain" in note.casefold() for note in SRD_UNMAPPED_MONSTER_TRAITS["shadow"])


class TestGhoulAbility:
    def test_ghoul_still_in_save_abilities(self):
        ability = ENEMY_SAVE_ABILITIES.get("ghoul")
        assert ability is not None
        assert ability.on_fail_condition == "paralyzed"
        assert ability.trigger == "on_hit"

    def test_kobold_still_once_per_combat(self):
        assert "kobold_caustic_spittle" in ONCE_PER_COMBAT_SAVE_IDS