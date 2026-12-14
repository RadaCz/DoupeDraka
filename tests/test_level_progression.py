"""Tests for L4 ASI and L5 class features added in Batch 3."""
import random

from app.engine.class_features import ASI_BOOST, ABILITY_CAP, reconcile_level_gated_features
from app.engine.service import GameEngine, XP_THRESHOLD


def _hero(character_class: str, seed: int = 42) -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(seed))
    hero = game.create_character(1, "Test", "human", character_class)
    return game, hero


def _level_up_to(game: GameEngine, hero, target_level: int) -> None:
    while hero.level < target_level:
        hero.xp += XP_THRESHOLD
        events, _ = game._level_up(hero)
        assert hero.level <= target_level, f"Level jumped too far: {hero.level}"
        if hero.pending_ability_score_improvement:
            primary = {
                "fighter": "strength",
                "rogue": "dexterity",
                "cleric": "wisdom",
                "wizard": "intelligence",
            }.get(hero.character_class, "strength")
            candidates = [primary, "strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]
            ability = next(
                (name for name in candidates if hero.abilities.get(name, 10) + ASI_BOOST <= ABILITY_CAP),
                None,
            )
            assert ability is not None
            result, _ = game.resolve_action(hero, f"Improve {ability} by {ASI_BOOST}", None)
            assert result.state_changed
            assert not hero.pending_ability_score_improvement


class TestLevelFourASI:
    def test_max_level_is_now_5(self):
        from app.engine.ruleset_v1 import MAX_MVP_LEVEL

        assert MAX_MVP_LEVEL == 5

    def test_fighter_primary_stat_increases_at_level_4(self):
        game, hero = _hero("fighter")
        primary_before = hero.abilities["strength"]
        _level_up_to(game, hero, 4)
        assert hero.level == 4
        expected = min(ABILITY_CAP, primary_before + ASI_BOOST)
        assert hero.abilities["strength"] == expected

    def test_wizard_primary_stat_increases_at_level_4(self):
        game, hero = _hero("wizard")
        primary_before = hero.abilities["intelligence"]
        _level_up_to(game, hero, 4)
        expected = min(ABILITY_CAP, primary_before + ASI_BOOST)
        assert hero.abilities["intelligence"] == expected

    def test_asi_does_not_exceed_ability_cap(self):
        game, hero = _hero("fighter")
        hero.abilities["strength"] = 20
        _level_up_to(game, hero, 4)
        assert hero.abilities["strength"] == 20

    def test_asi_message_in_level_up_events(self):
        game, hero = _hero("fighter")
        _level_up_to(game, hero, 3)
        hero.xp += XP_THRESHOLD
        events, _ = game._level_up(hero)
        assert hero.level == 4
        assert any("Ability Score Improvement" in e for e in events), (
            f"Level-up events missing ASI message: {events}"
        )

    def test_level_four_waits_for_player_choice_and_keeps_other_turns_unchanged(self):
        game, hero = _hero("cleric")
        _level_up_to(game, hero, 3)
        before = dict(hero.abilities)
        hero.xp += XP_THRESHOLD

        events, facts = game._grant_xp(hero, 0)
        denied, _ = game.resolve_action(hero, "look around", None)

        assert hero.level == 4
        assert hero.pending_ability_score_improvement is True
        assert hero.abilities == before
        assert facts["pending_ability_score_improvement"] is True
        assert any("two ability points" in event for event in events)
        assert denied.action_rejected and not denied.state_changed
        assert hero.pending_ability_score_improvement is True
        assert hero.abilities == before

    def test_invalid_or_over_cap_choice_is_rejected_without_mutation(self):
        game, hero = _hero("fighter")
        _level_up_to(game, hero, 3)
        hero.abilities["strength"] = 19
        hero.xp += XP_THRESHOLD
        game._grant_xp(hero, 0)
        before = (dict(hero.abilities), hero.hp, hero.max_hp, hero.xp)

        wrong_points, _ = game.resolve_action(hero, "Improve Strength by 1", None)
        over_cap, _ = game.resolve_action(hero, "Improve Strength by 2", None)

        assert wrong_points.action_rejected and not wrong_points.state_changed
        assert over_cap.action_rejected and not over_cap.state_changed
        assert hero.pending_ability_score_improvement is True
        assert (hero.abilities, hero.hp, hero.max_hp, hero.xp) == before

    def test_split_choice_updates_two_scores_and_constitution_hp_persists(self):
        from dataclasses import asdict

        from app.engine.equipment import load_character_state

        game, hero = _hero("wizard")
        _level_up_to(game, hero, 3)
        hero.abilities["constitution"] = 13
        hero.hp = hero.max_hp - 3
        hero.xp += XP_THRESHOLD
        game._grant_xp(hero, 0)
        before_max_hp = hero.max_hp
        before_hp = hero.hp
        before_dexterity = hero.abilities["dexterity"]

        result, _ = game.resolve_action(hero, "Zvyš odolnost a obratnost o 1", None)

        assert result.state_changed and not result.action_rejected
        assert hero.abilities["constitution"] == 14
        assert hero.abilities["dexterity"] == before_dexterity + 1
        assert hero.max_hp == before_max_hp + hero.level
        assert hero.hp == before_hp + hero.level
        assert hero.max_hp - hero.hp == 3
        assert result.level_up_facts["constitution_hp_gain"] == hero.level
        saved = load_character_state(asdict(hero))
        assert saved.pending_ability_score_improvement is False
        assert saved.abilities == hero.abilities
        assert saved.hp == hero.hp

    def test_dexterity_choice_recalculates_armor_class(self):
        from app.engine.equipment import refresh_armor_class

        game, hero = _hero("wizard")
        hero.item_instances = []
        hero.inventory = []
        hero.abilities["dexterity"] = 12
        refresh_armor_class(hero)
        _level_up_to(game, hero, 3)
        hero.xp += XP_THRESHOLD
        game._grant_xp(hero, 0)
        before_ac = hero.armor_class

        game.resolve_action(hero, "Improve Dexterity by 2", None)

        assert hero.abilities["dexterity"] == 14
        assert hero.armor_class == before_ac + 1

    def test_saved_xp_resumes_level_five_after_choice(self):
        game, hero = _hero("fighter")
        _level_up_to(game, hero, 3)

        game._grant_xp(hero, XP_THRESHOLD * 2)

        assert hero.level == 4
        assert hero.xp == XP_THRESHOLD
        assert hero.pending_ability_score_improvement is True

        result, _ = game.resolve_action(hero, "Improve Strength by 2", None)

        assert hero.level == 5
        assert hero.xp == 0
        assert hero.extra_attack_available is True
        assert result.level_up_facts["new_level"] == 5
        assert result.level_up_facts["ability_score_improvements"][0]["ability"] == "strength"


class TestLevelFiveFeatures:
    def test_fighter_gets_extra_attack_at_level_5(self):
        game, hero = _hero("fighter")
        _level_up_to(game, hero, 5)
        assert hero.level == 5
        assert hero.extra_attack_available is True

    def test_rogue_gets_uncanny_dodge_at_level_5(self):
        game, hero = _hero("rogue")
        _level_up_to(game, hero, 5)
        assert hero.level == 5
        assert hero.uncanny_dodge_available is True

    def test_cleric_gets_destroy_undead_at_level_5(self):
        game, hero = _hero("cleric")
        _level_up_to(game, hero, 5)
        assert hero.level == 5
        assert hero.destroy_undead_available is True

    def test_wizard_no_boolean_flag_at_level_5(self):
        game, hero = _hero("wizard")
        _level_up_to(game, hero, 5)
        assert hero.level == 5
        assert 3 in hero.spell_slots or 3 in hero.max_spell_slots

    def test_level_5_features_persist_as_defaults(self):
        game, hero = _hero("fighter")
        hero.level = 5
        hero.extra_attack_available = False
        reconcile_level_gated_features(hero)
        assert hero.extra_attack_available is True

    def test_xp_cap_at_max_level(self):
        game, hero = _hero("fighter")
        _level_up_to(game, hero, 5)
        assert hero.level == 5
        hero.xp += XP_THRESHOLD * 10
        game._level_up(hero)
        assert hero.level == 5


class TestRunSummaryAndHardcore:
    def test_new_character_has_zero_total_turns(self):
        _, hero = _hero("fighter")
        assert getattr(hero, "total_turns", 0) == 0

    def test_new_character_not_hardcore_by_default(self):
        _, hero = _hero("fighter")
        assert getattr(hero, "hardcore_mode", False) is False

    def test_hardcore_mode_set_via_apply_settings(self):
        game, hero = _hero("fighter")
        game.apply_settings(hero, hardcore_mode=True)
        assert hero.hardcore_mode is True

    def test_hardcore_mode_defeat_does_not_revive(self):
        game, hero = _hero("fighter")
        hero.hardcore_mode = True
        hero.in_combat = True
        events = game._recover_from_combat_defeat(hero)
        assert hero.hp == 0
        assert hero.death_state == "fallen"
        assert not hero.in_combat
        assert any("Hardcore" in e or "hardcore" in e.lower() for e in events)

    def test_normal_mode_defeat_revives(self):
        game, hero = _hero("fighter")
        hero.hardcore_mode = False
        hero.in_combat = True
        game._recover_from_combat_defeat(hero)
        assert hero.hp == 1
        assert hero.death_state == "alive"

    def test_run_seed_set_via_apply_settings(self):
        game, hero = _hero("fighter")
        game.apply_settings(hero, run_seed=20261202)
        assert hero.run_seed == 20261202

    def test_today_seed_is_valid_integer(self):
        from app.engine.daily_seed import today_seed

        seed = today_seed()
        assert isinstance(seed, int)
        assert seed > 20200000
