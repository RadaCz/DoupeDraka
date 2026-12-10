"""Sprint AE-1 — altar, bandit mercy, and Nib pricing consequences."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.engine.economy_balance import (
    ALTAR_BELL_RETURN_GOLD_PENALTY_GP,
    BANDIT_OWED_POTION_SURCHARGE_GP,
    BANDIT_REFUSE_POTION_SURCHARGE_GP,
    FLAG_CALDUS_RESPECT_HEAL_USED,
    FLAG_MC_BANDIT_OWED,
    HEALING_POTION_PRICE_GP,
    QUEST_BELL_RETURN_GOLD_GP,
    bandit_refuse_heat_active,
    healing_potion_price_gp,
)
from app.engine.moral_choices import try_moral_choice
from app.engine.quests import resolve_main_quest_step
from app.engine.service import GameEngine
from app.engine.shop import shop_catalog_message


def _shrine_hero(game: GameEngine):
    hero = game.create_character(1, "Hero", "human", "cleric")
    hero.location = "The Shrine of the Forgotten"
    return hero


def test_bell_return_reduced_after_altar_theft():
    game = GameEngine()
    hero = _shrine_hero(game)
    hero.quest_flags = {
        "bell_found": True,
        "bell_acquired": True,
        "mc_took_altar_gold": True,
    }
    hero.inventory.append("Shrine bell")
    start = hero.gold
    result = resolve_main_quest_step(hero, "return", "return_bell", game._level_up)
    assert result and result.state_changed
    assert hero.gold == start + QUEST_BELL_RETURN_GOLD_GP - ALTAR_BELL_RETURN_GOLD_PENALTY_GP
    assert any("offering" in line.casefold() for line in result.events)


def test_bell_return_full_gold_without_altar_theft():
    game = GameEngine()
    hero = _shrine_hero(game)
    hero.quest_flags = {"bell_found": True, "bell_acquired": True}
    hero.inventory.append("Shrine bell")
    start = hero.gold
    result = resolve_main_quest_step(hero, "return", "return_bell", game._level_up)
    assert result and result.state_changed
    assert hero.gold == start + QUEST_BELL_RETURN_GOLD_GP


def test_caldus_respect_heal_once_via_talk():
    game = GameEngine()
    hero = _shrine_hero(game)
    hero.quest_flags = {"mc_respected_altar": True}
    hero.hp = max(1, hero.max_hp - 5)
    talk1, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert talk1.state_changed
    assert hero.hp > hero.max_hp - 5
    assert hero.quest_flags.get(FLAG_CALDUS_RESPECT_HEAL_USED)
    hp_after = hero.hp
    talk2, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert hero.hp == hp_after


def test_help_bandit_rejected_without_potion():
    game = GameEngine()
    hero = game.create_character(1, "Rogue", "human", "rogue")
    hero.location = "The Bandit Camp"
    result, _ = game.resolve_action(hero, "help the bandit", None)
    assert result is not None
    assert not result.state_changed
    assert not hero.quest_flags.get("mc_wounded_bandit_seen")
    assert not hero.quest_flags.get(FLAG_MC_BANDIT_OWED)


def test_help_bandit_consumes_potion_and_sets_owed():
    game = GameEngine()
    hero = game.create_character(1, "Rogue", "human", "rogue")
    hero.location = "The Bandit Camp"
    hero.inventory.append("healing potion")
    start_xp = hero.xp
    result, _ = game.resolve_action(hero, "help the bandit", None)
    assert result.state_changed
    assert hero.xp == start_xp + 20
    assert hero.quest_flags.get("mc_helped_bandit")
    assert hero.quest_flags.get(FLAG_MC_BANDIT_OWED)
    assert "potion" not in " ".join(hero.inventory).casefold()


def test_help_bandit_idempotent_after_success():
    game = GameEngine()
    hero = game.create_character(1, "Rogue", "human", "rogue")
    hero.location = "The Bandit Camp"
    hero.inventory.append("healing potion")
    first, _ = game.resolve_action(hero, "help the bandit", None)
    assert first.state_changed
    xp = hero.xp
    second, _ = game.resolve_action(hero, "help the bandit", None)
    assert not second.state_changed
    assert hero.xp == xp


def test_nib_potion_surcharge_while_bandit_owed():
    game = GameEngine()
    hero = game.create_character(1, "Buyer", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags[FLAG_MC_BANDIT_OWED] = True
    hero.gold = HEALING_POTION_PRICE_GP + BANDIT_OWED_POTION_SURCHARGE_GP
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP + BANDIT_OWED_POTION_SURCHARGE_GP
    catalog = shop_catalog_message(hero)
    assert f"{HEALING_POTION_PRICE_GP + BANDIT_OWED_POTION_SURCHARGE_GP} gp" in catalog
    buy, _ = game.resolve_action(hero, "buy healing potion", None)
    assert buy.state_changed
    assert hero.gold == 0


def test_nib_surcharge_cleared_after_chapter_complete():
    flags = {FLAG_MC_BANDIT_OWED: True, "chapter_one_complete": True}
    assert healing_potion_price_gp(flags) == HEALING_POTION_PRICE_GP


def test_nib_potion_surcharge_while_bandit_refuse_heat():
    flags = {"mc_refused_bandit": True, "mc_bandit_refuse_scrap_taken": True}
    assert bandit_refuse_heat_active(flags)
    assert healing_potion_price_gp(flags) == (
        HEALING_POTION_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP
    )
    flags["mc_bandit_refuse_iou_collected"] = True
    assert not bandit_refuse_heat_active(flags)
    assert healing_potion_price_gp(flags) == HEALING_POTION_PRICE_GP


def test_caldus_respect_heal_blocked_while_bandit_refuse_heat():
    game = GameEngine()
    hero = game.create_character(1, "Cleric", "human", "cleric")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["mc_respected_altar"] = True
    hero.quest_flags["mc_refused_bandit"] = True
    hero.hp = max(1, hero.max_hp - 5)
    before = hero.hp
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert hero.hp == before
    assert not hero.quest_flags.get(FLAG_CALDUS_RESPECT_HEAL_USED)
    blob = " ".join(talk.events).casefold()
    assert "iou" in blob or "refus" in blob or "hard justice" in blob


def test_ae1_flags_survive_encode_decode():
    game = GameEngine()
    hero = game.create_character(1, "Save", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.inventory.append("healing potion")
    try_moral_choice(hero, "help the bandit")
    hero.quest_flags["mc_took_altar_gold"] = True
    blob = encode_character_state(asdict(hero))
    restored = decode_character_state(blob)
    flags = restored["quest_flags"]
    assert flags.get(FLAG_MC_BANDIT_OWED)
    assert flags.get("mc_helped_bandit")
    assert flags.get("mc_took_altar_gold")


def test_try_moral_choice_no_potion_leaves_choice_open():
    game = GameEngine()
    hero = game.create_character(1, "T", "human", "fighter")
    hero.location = "The Bandit Camp"
    outcome = try_moral_choice(hero, "help the bandit")
    assert outcome == (
        False,
        "You have no healing potion to give the wounded bandit. "
        "Fetch one from your pack or Nib's stall before you help.",
        False,
    )
    hero.inventory.append("healing potion")
    outcome2 = try_moral_choice(hero, "help the bandit")
    assert outcome2 and outcome2[2] is True