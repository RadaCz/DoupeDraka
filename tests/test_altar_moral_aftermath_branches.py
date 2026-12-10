"""Shrine altar moral choice — playable Market aftermath (not dialogue-only)."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.altar_moral_aftermath import FLAG_COINS_WASHED, FLAG_FAVOR_CLAIMED
from app.engine.economy_balance import (
    ALTAR_COIN_HEAT_SURCHARGE_GP,
    ALTAR_COIN_WASH_COST_GP,
    ALTAR_PILGRIM_FAVOR_GP,
    HEALING_POTION_PRICE_GP,
    healing_potion_price_gp,
)
from app.engine.service import GameEngine

SHRINE = "The Shrine of the Forgotten"
MARKET = "The Goblin Market"


def _hero_at_shrine(*, respected: bool = False, took: bool = False):
    game = GameEngine()
    hero = game.create_character(1, "AltarBranch", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags["bell_quest_accepted"] = True
    if respected:
        hero.quest_flags["mc_altar_seen"] = True
        hero.quest_flags["mc_respected_altar"] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(hero, "mc_respected_altar")
    if took:
        hero.quest_flags["mc_altar_seen"] = True
        hero.quest_flags["mc_took_altar_gold"] = True
        hero.gold += 15
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(hero, "mc_took_altar_gold")
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_respect_branch_market_pilgrim_favor_grants_charity_gold():
    game, hero = _hero_at_shrine(respected=True)
    before_gold = hero.gold
    hero.location = MARKET
    pkg = build_scene_package(hero)
    assert "market.claim_pilgrim_favor" in _ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "pilgrim" in facts or "charity" in facts or "altar" in facts

    result, _ = game.resolve_action(hero, "claim the shrine pilgrim favor", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_FAVOR_CLAIMED)
    assert hero.gold == before_gold + ALTAR_PILGRIM_FAVOR_GP

    pkg2 = build_scene_package(hero)
    assert "market.claim_pilgrim_favor" not in _ids(pkg2)
    assert any("pilgrim charity" in f.casefold() or "already paid" in f.casefold() for f in pkg2["description_facts"])


def test_respect_clarification_without_respect_flag_does_not_mutate():
    game, hero = _hero_at_shrine()
    hero.location = MARKET
    before_flags = dict(hero.quest_flags)
    before_gold = hero.gold
    result, _ = game.resolve_action(hero, "claim the shrine pilgrim favor", None)
    assert not result.state_changed
    assert hero.quest_flags == before_flags
    assert hero.gold == before_gold


def test_take_branch_coin_heat_and_wash_clears_surcharge():
    game, hero = _hero_at_shrine(took=True)
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP + ALTAR_COIN_HEAT_SURCHARGE_GP

    hero.location = MARKET
    pkg = build_scene_package(hero)
    assert "market.wash_pilgrim_coins" in _ids(pkg)
    risk_ids = {r["risk_id"] for r in pkg["risks"]}
    assert "market_pilgrim_coin_heat" in risk_ids

    hero.gold = ALTAR_COIN_WASH_COST_GP - 1
    poor, _ = game.resolve_action(hero, "pay Nib to wash the pilgrim coins", None)
    assert not poor.state_changed
    assert not hero.quest_flags.get(FLAG_COINS_WASHED)
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP + ALTAR_COIN_HEAT_SURCHARGE_GP

    hero.gold = 20
    before = hero.gold
    wash, _ = game.resolve_action(hero, "pay Nib to wash the pilgrim coins", None)
    assert wash.state_changed
    assert hero.quest_flags.get(FLAG_COINS_WASHED)
    assert hero.gold == before - ALTAR_COIN_WASH_COST_GP
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP

    pkg2 = build_scene_package(hero)
    assert "market.wash_pilgrim_coins" not in _ids(pkg2)
    assert "market_pilgrim_coin_heat" not in {r["risk_id"] for r in pkg2["risks"]}


def test_altar_decision_messages_hint_market_and_persist_after_reload_shape():
    game, hero = _hero_at_shrine()
    respect, _ = game.resolve_action(hero, "respect the altar", None)
    assert respect.state_changed
    assert hero.quest_flags.get("mc_respected_altar")
    assert "nib" in " ".join(respect.events).casefold() or "market" in " ".join(respect.events).casefold()

    game2, thief = _hero_at_shrine()
    took, _ = game2.resolve_action(thief, "take the altar gold", None)
    assert took.state_changed
    assert thief.quest_flags.get("mc_took_altar_gold")
    assert "wash" in " ".join(took.events).casefold() or "nib" in " ".join(took.events).casefold()


def test_caldus_talk_recalls_washed_pilgrim_coins():
    """Shrine campaign fact exists after wash; Caldus talk must echo it (not only Nib)."""
    from app.campaign_facts import recall_lines_for_context, record_fact_for_quest_flag

    game, hero = _hero_at_shrine(took=True)
    hero.quest_flags[FLAG_COINS_WASHED] = True
    record_fact_for_quest_flag(hero, FLAG_COINS_WASHED)
    hero.location = SHRINE

    facts = " ".join(
        recall_lines_for_context(hero, location=SHRINE, npc_id="caldus")
    ).casefold()
    assert "wash" in facts or "pilgrim" in facts

    before = dict(hero.quest_flags)
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    text = " ".join(result.events).casefold()
    assert "wash" in text or "pilgrim mark" in text or "pilgrim marks" in text
    assert "nib" in text
    assert "empty bowl" in text or "bowl" in text
    assert hero.quest_flags == before


def test_caldus_talk_unwashed_theft_keeps_lingering_gaze():
    game, hero = _hero_at_shrine(took=True)
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    text = " ".join(result.events).casefold()
    assert "gaze lingers" in text or "cracked altar" in text
    assert "washed the pilgrim" not in text


def test_claim_favor_at_market_changes_caldus_talk_after_reload():
    """Respect → Market claim favor → Shrine Caldus names Nib charity; survives reload shape."""
    from app.campaign_facts import recall_lines_for_context

    game, hero = _hero_at_shrine(respected=True)
    respect_talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    respect_text = " ".join(respect_talk.events).casefold()
    assert "reassured" in respect_text or "untouched" in respect_text or "offering" in respect_text
    assert "already paid pilgrim charity" not in respect_text

    hero.location = MARKET
    before_gold = hero.gold
    claim, _ = game.resolve_action(hero, "claim the shrine pilgrim favor", None)
    assert claim.state_changed
    assert hero.quest_flags.get(FLAG_FAVOR_CLAIMED)
    assert hero.gold == before_gold + ALTAR_PILGRIM_FAVOR_GP

    # ScenePackage at shrine already promised Caldus knows — talk must deliver.
    hero.location = SHRINE
    pkg = build_scene_package(hero)
    assert any(
        "nib" in f.casefold() and "charity" in f.casefold() for f in pkg["description_facts"]
    )
    recall = " ".join(
        recall_lines_for_context(hero, location=SHRINE, npc_id="caldus")
    ).casefold()
    assert "paid pilgrim charity" in recall or (
        "charity" in recall and "nib" in recall and "paid" in recall
    )

    before_flags = dict(hero.quest_flags)
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    text = " ".join(talk.events).casefold()
    assert "nib" in text
    assert "charity" in text or "pilgrim charity" in text
    assert "paid" in text
    assert hero.quest_flags == before_flags

    # Reload shape: fresh engine + copied persisted flags/inventory/gold/location.
    game2 = GameEngine()
    hero2 = game2.create_character(2, "AltarFavorReload", "human", "fighter")
    hero2.location = SHRINE
    hero2.gold = hero.gold
    hero2.inventory = list(hero.inventory)
    hero2.quest_flags = dict(hero.quest_flags)
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(hero2, FLAG_FAVOR_CLAIMED)
    talk2, _ = game2.resolve_action(hero2, "talk to Caldus", None)
    text2 = " ".join(talk2.events).casefold()
    assert "nib" in text2
    assert "charity" in text2 or "pilgrim charity" in text2
    assert "paid" in text2
    assert hero2.quest_flags.get(FLAG_FAVOR_CLAIMED)
