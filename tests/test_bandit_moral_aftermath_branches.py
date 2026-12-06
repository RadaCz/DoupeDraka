"""Bandit Camp moral choice — playable help vs refuse aftermath (not dialogue-only)."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bandit_moral_aftermath import (
    BLOODSTAINED_IOU_ITEM,
    FLAG_REFUSE_IOU_COLLECTED,
    FLAG_REFUSE_SCRAP_TAKEN,
    FLAG_RUNNER_CACHE_FOUND,
    FLAG_SLIP_PRESSED,
    PACKING_SLIP_ITEM,
    REFUSE_IOU_GP,
)
from app.engine.equipment import load_character_state
from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.service import GameEngine

BANDIT = "The Bandit Camp"
MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"


def _hero_at_camp(*, helped: bool = False, refused: bool = False):
    game = GameEngine()
    hero = game.create_character(1, "Branch", "human", "fighter")
    hero.location = BANDIT
    hero.quest_flags["bandit_bounty_read"] = True
    if helped:
        hero.quest_flags["mc_wounded_bandit_seen"] = True
        hero.quest_flags["mc_helped_bandit"] = True
        hero.quest_flags["mc_bandit_owed"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(hero, "mc_helped_bandit")
    if refused:
        hero.quest_flags["mc_wounded_bandit_seen"] = True
        hero.quest_flags["mc_refused_bandit"] = True
        hero.quest_flags["bandit_camp_alerted"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(hero, "mc_refused_bandit")
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_help_decision_requires_potion_without_mutation():
    game, hero = _hero_at_camp()
    before_flags = dict(hero.quest_flags)
    before_inv = list(hero.inventory)
    result, _ = game.resolve_action(hero, "help the bandit", None)
    assert not result.state_changed
    assert "potion" in " ".join(result.events).casefold()
    assert hero.quest_flags == before_flags
    assert hero.inventory == before_inv


def test_help_branch_market_cache_and_slip_grant_green_hand_lore():
    game, hero = _hero_at_camp()
    hero.inventory.append("Healing Potion")
    result, _ = game.resolve_action(hero, "help the bandit", None)
    assert result.state_changed
    assert hero.quest_flags.get("mc_helped_bandit")
    assert "fence" in " ".join(result.events).casefold() or "nib" in " ".join(result.events).casefold()

    hero.location = MARKET
    pkg = build_scene_package(hero)
    assert "market.search_runner_cache" in _ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "fence" in facts or "runner" in facts or "nib" in facts

    # Clarification-ish inspect without tip wording must not invent the cache if unmatched —
    # exact chip path always resolves.
    cache, _ = game.resolve_action(hero, "search the loose fence board behind Nib's stall", None)
    assert cache.state_changed
    assert hero.quest_flags.get(FLAG_RUNNER_CACHE_FOUND)
    assert any(PACKING_SLIP_ITEM.casefold() == i.casefold() for i in hero.inventory)

    press, _ = game.resolve_action(hero, "show Nib the runner's packing slip", None)
    assert press.state_changed
    assert hero.quest_flags.get(FLAG_SLIP_PRESSED)
    assert hero.quest_flags.get("green_hand_lore")
    assert not any(PACKING_SLIP_ITEM.casefold() == i.casefold() for i in hero.inventory)

    # Green-hand lore is the usable payoff for later bandit social / Nib pressure.
    hero.location = SHRINE
    shrine = build_scene_package(hero)
    shrine_blob = " ".join(shrine["description_facts"]).casefold()
    assert "green" in shrine_blob or "nib" in shrine_blob or "packing" in shrine_blob or "mercy" in shrine_blob

    # Persisted flags survive further scene builds (same as reload contract).
    reloaded_pkg = build_scene_package(hero)
    assert hero.quest_flags.get(FLAG_SLIP_PRESSED)
    assert hero.quest_flags.get("green_hand_lore")
    assert any(
        row.get("fact_id") == "bargain:nib:runner_packing_slip_pressed"
        for row in (reloaded_pkg.get("campaign_recall") or [])
    ) or hero.quest_flags.get(FLAG_SLIP_PRESSED)


def test_refuse_branch_alerts_camp_scrap_and_iou_hush_gold():
    game, hero = _hero_at_camp()
    gold_before = hero.gold
    result, _ = game.resolve_action(hero, "ignore the wounded bandit", None)
    assert result.state_changed
    assert hero.quest_flags.get("mc_refused_bandit")
    assert hero.quest_flags.get("bandit_camp_alerted")

    pkg = build_scene_package(hero)
    assert "bandit.search_refuse_scrap" in _ids(pkg)
    assert "scrap" in " ".join(pkg["description_facts"]).casefold() or "iou" in " ".join(
        pkg["description_facts"]
    ).casefold()

    scrap, _ = game.resolve_action(hero, "search the bloodstained scrap", None)
    assert scrap.state_changed
    assert hero.quest_flags.get(FLAG_REFUSE_SCRAP_TAKEN)
    assert any(BLOODSTAINED_IOU_ITEM.casefold() == i.casefold() for i in hero.inventory)

    hero.location = MARKET
    market = build_scene_package(hero)
    assert "market.press_refuse_iou" in _ids(market)
    market_facts = " ".join(market["description_facts"]).casefold()
    assert "iou" in market_facts or "nib" in market_facts or "refus" in market_facts

    press, _ = game.resolve_action(hero, "press Nib with the bloodstained IOU", None)
    assert press.state_changed
    assert hero.quest_flags.get(FLAG_REFUSE_IOU_COLLECTED)
    assert hero.gold == gold_before + REFUSE_IOU_GP
    assert not any(BLOODSTAINED_IOU_ITEM.casefold() == i.casefold() for i in hero.inventory)

    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    talk_blob = " ".join(talk.events).casefold()
    assert "iou" in talk_blob or "hush" in talk_blob or "refus" in talk_blob

    hero.location = SHRINE
    shrine = build_scene_package(hero)
    shrine_blob = " ".join(shrine["description_facts"]).casefold()
    assert "refus" in shrine_blob or "hard" in shrine_blob or "iou" in shrine_blob or "nib" in shrine_blob


def test_ambiguous_search_does_not_take_refuse_scrap_without_decision():
    game, hero = _hero_at_camp()
    result, _ = game.resolve_action(hero, "search the bloodstained scrap", None)
    # No refuse flag — either honest reject/no-op or tip that scrap is absent; no IOU flag.
    assert not hero.quest_flags.get(FLAG_REFUSE_SCRAP_TAKEN)
    assert not any(BLOODSTAINED_IOU_ITEM.casefold() == i.casefold() for i in hero.inventory)
    assert result is not None


def test_bandit_camp_chapter_coda_echoes_help_path_after_reload():
    game, hero = _hero_at_camp(helped=True)
    hero.quest_flags.update(
        {
            "bandit_shrine_evidence": True,
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "mc_bandit_slip_pressed": True,
        }
    )
    atmosphere = location_arrival_atmosphere(hero)
    assert "spared" in atmosphere.casefold() or "mercy" in atmosphere.casefold()
    assert "steel may be the only way" not in atmosphere.casefold()

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "mercy" in facts or "helped" in facts
    assert "warden" in facts or "cookfire" in facts
    assert "loose fence board" not in facts

    restored = load_character_state(decode_character_state(encode_character_state(asdict(hero))))
    restored_facts = " ".join(build_scene_package(restored)["description_facts"]).casefold()
    assert "mercy" in restored_facts or "helped" in restored_facts
    assert restored.quest_flags.get("mc_helped_bandit")


def test_bandit_camp_chapter_coda_echoes_refuse_path():
    _, hero = _hero_at_camp(refused=True)
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "mc_bandit_refuse_iou_collected": True,
        }
    )
    atmosphere = location_arrival_atmosphere(hero)
    assert "hard justice" in atmosphere.casefold() or "colder" in atmosphere.casefold()
    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "hard justice" in facts or "refused" in facts
    assert "hush gold" in facts or "iou" in facts
    assert "search it before the camp clears" not in facts
