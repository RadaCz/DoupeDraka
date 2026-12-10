"""Open Intent honesty — pilgrim favor / refuse-IOU / wash coins bind past market talk."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.market_open_intent import classify_market_approach
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

MARKET = "The Goblin Market"


def _hero_at_market(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Aftermath Intent", "human", "rogue")
    hero.location = MARKET
    hero.quest_flags.update(flags)
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("ask Nib for pilgrim charity", "claim_favor"),
        ("I want the pilgrim charity gold from Nib", "claim_favor"),
        ("Vyžádám si poutnický milodar u Niba", "claim_favor"),
        ("Chci od Niba poutnickou charitu", "claim_favor"),
        ("Vezmu si poutnický milodar", "claim_favor"),
        ("Vezmu si milodar", "claim_favor"),
        ("Beru poutnický milodar", "claim_favor"),
        ("Collect hush gold for the IOU from Nib", "press_refuse_iou"),
        ("Confront Nib with the refused bandit's IOU", "press_refuse_iou"),
        ("Předložím Nibovi zakrvácený dluhopis", "press_refuse_iou"),
        ("Chci od Niba výkupné za ten úpis", "press_refuse_iou"),
        ("Ask Nib to clean the altar coins", "wash_coins"),
        ("Umyj poutnické mince", "wash_coins"),
        ("Umyju poutnické mince", "wash_coins"),
        ("Zaplatím Nibovi za vyprání poutnických mincí", "wash_coins"),
        ("Talk to Nib.", "talk_nib"),
    ],
)
def test_classify_market_aftermath_approaches(phrase, approach):
    assert classify_market_approach(phrase) == approach


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("ask Nib for pilgrim charity", "en"),
        ("I want the pilgrim charity gold from Nib", "en"),
        ("Collect pilgrim favor at Nib's stall", "en"),
        ("Vyžádám si poutnický milodar u Niba", "cs"),
        ("Chci od Niba poutnickou charitu", "cs"),
        ("Získám milodar za respekt k oltáři", "cs"),
        ("Vezmu si poutnický milodar", "cs"),
        ("Vezmu si milodar", "cs"),
        ("Beru poutnický milodar", "cs"),
    ],
)
def test_natural_claim_favor_maps_and_resolves(phrase, language):
    game, hero = _hero_at_market(mc_respected_altar=True)
    before_gold = hero.gold
    pkg = build_scene_package(hero)
    assert "market.claim_pilgrim_favor" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "market.claim_pilgrim_favor"
    assert proposal.needs_clarification is False
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_altar_favor_claimed") is True
    assert hero.gold > before_gold


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Collect hush gold for the IOU from Nib", "en"),
        ("Confront Nib with the refused bandit's IOU", "en"),
        ("Make Nib pay for this bloody debt scrap", "en"),
        ("Předložím Nibovi zakrvácený dluhopis", "cs"),
        ("Chci od Niba výkupné za ten úpis", "cs"),
    ],
)
def test_natural_press_refuse_iou_maps_and_resolves(phrase, language):
    game, hero = _hero_at_market(
        mc_refused_bandit=True,
        mc_bandit_refuse_scrap_taken=True,
    )
    hero.inventory.append("Bloodstained IOU")
    before_gold = hero.gold
    pkg = build_scene_package(hero)
    assert "market.press_refuse_iou" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "market.press_refuse_iou"
    assert proposal.needs_clarification is False
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_bandit_refuse_iou_collected") is True
    assert hero.gold > before_gold


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Ask Nib to clean the altar coins", "en"),
        ("wash the pilgrim marks", "en"),
        ("scrub the altar gold marks off", "en"),
        ("scrub the pilgrim marks from the coins", "en"),
        ("wash the pilgrim coins at Nib's stall", "en"),
        ("Zaplatím Nibovi za vyprání mincí", "cs"),
        ("Umyj poutnické mince", "cs"),
        ("Umyju poutnické mince", "cs"),
        ("Umyju poutnické mince u Niba", "cs"),
        ("Smyju značky z mincí", "cs"),
        ("Smyju poutnické značky z mincí", "cs"),
        ("Očistím oltářní zlato", "cs"),
        ("Očistím mince od poutnických značek", "cs"),
    ],
)
def test_natural_wash_coins_binds(phrase, language):
    _, hero = _hero_at_market(mc_took_altar_gold=True)
    pkg = build_scene_package(hero)
    assert "market.wash_pilgrim_coins" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "market.wash_pilgrim_coins"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_claim_favor_clarification_does_not_mutate():
    game, hero = _hero_at_market(mc_respected_altar=True)
    before_flags = dict(hero.quest_flags)
    before_gold = hero.gold
    pkg = build_scene_package(hero)
    clarify = lite_interpret("Something with Nib", pkg, language="en")
    assert clarify and clarify.needs_clarification
    assert clarify.interaction_id is None
    assert hero.quest_flags == before_flags
    assert hero.gold == before_gold
    assert not hero.quest_flags.get("mc_altar_favor_claimed")
    assert game is not None


def test_press_iou_unavailable_clarifies_without_ledger_demand_copy():
    _, hero = _hero_at_market()  # no refuse scrap
    pkg = build_scene_package(hero)
    proposal = lite_interpret(
        "Collect hush gold for the IOU from Nib",
        pkg,
        language="en",
    )
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    q = (proposal.clarification_question or "").casefold()
    assert "iou" in q or "bloodstained" in q or "úpis" in q or "not available" in q
    assert "ledger compensation" not in q
