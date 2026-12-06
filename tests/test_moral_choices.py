"""Tests for the moral choice system (Batch 2)."""
from app.engine.moral_choices import (
    get_moral_choice_for_location,
    moral_choice_prompt,
    try_moral_choice,
)
from app.engine.service import GameEngine


def _hero_at(location: str):
    game = GameEngine()
    hero = game.create_character(1, "Test", "human", "fighter")
    hero.location = location
    return game, hero


class TestMoralChoices:
    def test_choice_exists_for_bandit_camp(self):
        assert get_moral_choice_for_location("The Bandit Camp") is not None

    def test_choice_exists_for_shrine(self):
        assert get_moral_choice_for_location("The Shrine of the Forgotten") is not None

    def test_choice_exists_for_vault(self):
        assert get_moral_choice_for_location("The Vault of Echoes") is not None

    def test_no_choice_for_cellar(self):
        assert get_moral_choice_for_location("The Whispering Cellar") is None

    def test_prompt_shown_before_choice_made(self):
        _, hero = _hero_at("The Bandit Camp")
        prompt = moral_choice_prompt(hero)
        assert prompt is not None
        assert len(prompt) > 10

    def test_prompt_absent_after_choice_made(self):
        _, hero = _hero_at("The Bandit Camp")
        hero.inventory.append("healing potion")
        try_moral_choice(hero, "help the bandit")
        assert moral_choice_prompt(hero) is None

    def test_accept_sets_flag_and_gives_xp(self):
        game, hero = _hero_at("The Bandit Camp")
        hero.inventory.append("healing potion")
        starting_xp = hero.xp
        result = try_moral_choice(hero, "help the bandit", level_up=game._level_up)
        assert result is not None
        accepted, message, changed = result
        assert accepted is True
        assert changed
        assert hero.quest_flags.get("mc_helped_bandit")
        assert hero.quest_flags.get("mc_bandit_owed")
        assert hero.xp > starting_xp
        assert "potion" not in " ".join(hero.inventory).casefold()
        assert len(message) > 0

    def test_bandit_mercy_xp_triggers_level_up(self):
        game, hero = _hero_at("The Bandit Camp")
        hero.inventory.append("healing potion")
        hero.xp = 90
        result = try_moral_choice(hero, "help the bandit", level_up=game._level_up)
        assert result is not None
        assert result[0] is True
        assert hero.level == 2
        assert hero.xp == 10
        assert "LEVEL UP" in result[1]

    def test_decline_sets_flag_no_reward(self):
        _, hero = _hero_at("The Bandit Camp")
        starting_xp = hero.xp
        result = try_moral_choice(hero, "ignore him and walk past")
        assert result is not None
        accepted, message, changed = result
        assert accepted is False
        assert changed
        assert hero.quest_flags.get("mc_refused_bandit")
        assert hero.xp == starting_xp

    def test_choice_fires_at_most_once(self):
        _, hero = _hero_at("The Bandit Camp")
        hero.inventory.append("healing potion")
        try_moral_choice(hero, "help the bandit")
        result2 = try_moral_choice(hero, "help the bandit")
        assert result2 is None

    def test_irrelevant_action_does_not_trigger_choice(self):
        _, hero = _hero_at("The Bandit Camp")
        result = try_moral_choice(hero, "attack goblin")
        assert result is None

    def test_help_without_potion_does_not_consume_choice(self):
        _, hero = _hero_at("The Bandit Camp")
        result = try_moral_choice(hero, "help the bandit")
        assert result is not None
        assert result[2] is False
        assert not hero.quest_flags.get("mc_wounded_bandit_seen")

    def test_altar_gold_accepted(self):
        _, hero = _hero_at("The Shrine of the Forgotten")
        starting_gold = hero.gold
        result = try_moral_choice(hero, "take the gold")
        assert result is not None
        accepted, _, _ = result
        assert accepted is True
        assert hero.gold == starting_gold + 15

    def test_altar_gold_declined(self):
        _, hero = _hero_at("The Shrine of the Forgotten")
        starting_gold = hero.gold
        result = try_moral_choice(hero, "leave the offering")
        assert result is not None
        accepted, _, _ = result
        assert accepted is False
        assert hero.gold == starting_gold
        assert hero.quest_flags.get("mc_respected_altar")

    def test_prisoner_freed_gives_xp(self):
        _, hero = _hero_at("The Vault of Echoes")
        starting_xp = hero.xp
        result = try_moral_choice(hero, "free the prisoner")
        assert result is not None
        accepted, _, _ = result
        assert accepted is True
        assert hero.xp == starting_xp + 30

    def test_explicit_leave_them_abandons_captive(self):
        _, hero = _hero_at("The Vault of Echoes")
        result = try_moral_choice(hero, "leave them")
        assert result is not None
        accepted, _, changed = result
        assert accepted is False and changed
        assert hero.quest_flags.get("mc_abandoned_prisoner")
        assert hero.quest_flags.get("mc_captive_seen")

    def test_bare_leave_and_walk_do_not_abandon_captive(self):
        game, hero = _hero_at("The Vault of Echoes")
        hero.quest_flags["vault_falling_stones_triggered"] = True
        hero.quest_flags["vault_unlocked"] = True
        before = dict(hero.quest_flags)
        for phrase in ("leave", "walk", "walk away", "ignore", "odejdi", "jdi dál", "nech", "move on"):
            assert try_moral_choice(hero, phrase) is None, phrase
            result, _monster = game.resolve_action(hero, phrase, None)
            assert result.state_changed is False, phrase
        assert hero.quest_flags == before
        assert not hero.quest_flags.get("mc_abandoned_prisoner")
        assert not hero.quest_flags.get("mc_captive_seen")