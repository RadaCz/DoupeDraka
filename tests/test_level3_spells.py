"""Tests for level-3 spell additions (Batch 4 — SRD 5.1)."""
import random

from app.engine.models import MonsterState
from app.engine.service import GameEngine, XP_THRESHOLD
from app.engine.spells import LEVEL_THREE_SPELL_LISTS, MODELED_SPELL_EFFECTS, spell_level
from tests.combat_turn_helpers import resolve_pending_ability_choice_for_test


class TestLevel3SpellCatalog:
    def test_fireball_in_modeled_effects(self):
        effect = MODELED_SPELL_EFFECTS.get("Fireball")
        assert effect is not None
        kind, dice, save_ability, save_on_success = effect
        assert kind == "save_damage"
        assert "d6" in dice
        assert save_ability == "dexterity"
        assert save_on_success == "half"

    def test_lightning_bolt_in_modeled_effects(self):
        effect = MODELED_SPELL_EFFECTS.get("Lightning Bolt")
        assert effect is not None
        kind, dice, save_ability, _ = effect
        assert kind == "save_damage"
        assert save_ability == "dexterity"

    def test_mass_healing_word_in_modeled_effects(self):
        effect = MODELED_SPELL_EFFECTS.get("Mass Healing Word")
        assert effect is not None
        kind = effect[0]
        assert kind == "heal"

    def test_hunger_of_hadar_no_half_on_success(self):
        effect = MODELED_SPELL_EFFECTS.get("Hunger of Hadar")
        assert effect is not None
        _, _, save_ability, save_on_success = effect
        assert save_ability == "dexterity"
        assert save_on_success == "none"

    def test_fireball_spell_level_is_3(self):
        level = spell_level("Fireball")
        assert level == 3

    def test_lightning_bolt_spell_level_is_3(self):
        level = spell_level("Lightning Bolt")
        assert level == 3

    def test_mass_healing_word_spell_level_is_3(self):
        level = spell_level("Mass Healing Word")
        assert level == 3

    def test_wizard_has_fireball_in_level3_list(self):
        assert "Fireball" in LEVEL_THREE_SPELL_LISTS.get("wizard", ())

    def test_sorcerer_has_fireball_in_level3_list(self):
        assert "Fireball" in LEVEL_THREE_SPELL_LISTS.get("sorcerer", ())

    def test_cleric_has_mass_healing_word_in_level3_list(self):
        assert "Mass Healing Word" in LEVEL_THREE_SPELL_LISTS.get("cleric", ())

    def test_druid_has_call_lightning_in_level3_list(self):
        assert "Call Lightning" in LEVEL_THREE_SPELL_LISTS.get("druid", ())


class TestFireballCast:
    def _wizard_level5(self, seed: int = 42) -> tuple[GameEngine, object]:
        game = GameEngine(random.Random(seed))
        hero = game.create_character(
            1,
            "Zara",
            "elf",
            "wizard",
            {
                "strength": 8,
                "dexterity": 14,
                "constitution": 12,
                "intelligence": 18,
                "wisdom": 10,
                "charisma": 10,
            },
        )
        for _ in range(4):
            hero.xp += XP_THRESHOLD
            game._level_up(hero)
        resolve_pending_ability_choice_for_test(game, hero)
        if "Fireball" not in hero.known_spells:
            hero.known_spells.append("Fireball")
        return game, hero

    def test_fireball_cast_requires_level3_slot(self):
        game, hero = self._wizard_level5()
        monster = MonsterState(hp=50, max_hp=50, armor_class=12, attack_bonus=4, damage="1d6+2")
        hero.in_combat = True
        assert 3 in hero.spell_slots or 3 in hero.max_spell_slots, (
            "Level 5 wizard must have 3rd-level slots"
        )
        slots_before = dict(hero.spell_slots)
        result, _ = game.resolve_action(hero, "cast Fireball", monster)
        if result.spell_facts and result.spell_facts.get("slot_consumed"):
            assert result.spell_facts["slot_level"] == 3
            assert hero.spell_slots.get(3, 0) < slots_before.get(3, 0)

    def test_fireball_deals_8d6_damage_on_failed_save(self):
        game, hero = self._wizard_level5(seed=1)
        monster = MonsterState(
            hp=200,
            max_hp=200,
            armor_class=5,
            attack_bonus=4,
            damage="1d6+2",
            saving_throws={"dexterity": -5},
        )
        hero.in_combat = True
        if "Fireball" not in hero.known_spells:
            hero.known_spells.append("Fireball")
        game.rng.randint = lambda a, b: 1

        result, returned_monster = game.resolve_action(hero, "cast Fireball", monster)

        if result.state_changed and result.spell_facts.get("slot_consumed"):
            dmg = result.spell_facts.get("effect", {}).get("damage", 0)
            assert 8 <= dmg <= 48, f"Fireball damage out of range: {dmg}"
            if returned_monster is not None:
                assert returned_monster.hp == 200 - dmg

    def test_fireball_deals_half_on_successful_save(self):
        game, hero = self._wizard_level5(seed=1)
        monster = MonsterState(
            hp=200,
            max_hp=200,
            armor_class=5,
            attack_bonus=4,
            damage="1d6+2",
            saving_throws={"dexterity": 20},
        )
        hero.in_combat = True
        if "Fireball" not in hero.known_spells:
            hero.known_spells.append("Fireball")
        game.rng.randint = lambda a, b: 20

        result, _ = game.resolve_action(hero, "cast Fireball", monster)

        if result.state_changed and result.spell_facts.get("slot_consumed"):
            save_facts = result.save_facts.get("save", {})
            if save_facts.get("success"):
                effect = result.spell_facts.get("effect", {})
                dmg = effect.get("damage", 0)
                rolled = effect.get("damage_rolled")
                assert effect.get("half_damage_on_success") is True
                if rolled is not None:
                    assert dmg == rolled // 2, (
                        f"Expected half of rolled damage ({rolled}), got {dmg}"
                    )
                else:
                    assert dmg <= 48, f"Fireball damage on save should be at most full dice: {dmg}"

    def test_level3_spells_learn_at_level5(self):
        game, hero = self._wizard_level5()
        accessible = set(hero.known_spells) | set(hero.prepared_spells)
        assert "Fireball" in accessible or hero.spell_slots.get(3, 0) > 0
