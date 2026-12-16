"""Location-scoped Open Intent — Goblin Market free text → existing handlers."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.market_open_intent import classify_market_approach, market_open_intent_proposal
from app.director.scene_package import build_scene_package
from app.engine.models import CharacterState
from app.engine.service import GameEngine

MARKET = "The Goblin Market"


def _hero_at_market(**flags: bool) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "Market Intent", "human", "rogue")
    hero.location = MARKET
    for key, value in flags.items():
        hero.quest_flags[key] = value
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("Zeptám se Niba na ukradený zvon.", "ask_bell"),
        ("Where did the shrine bell go, Nib?", "ask_bell"),
        ("Ask Nib about the shrine bell.", "ask_bell"),
        ("Prohlédnu si Nibův stánek.", "inspect_stall"),
        ("I'll inspect Nib's stall carefully.", "inspect_stall"),
        ("Look over the wares on the counter.", "inspect_stall"),
        ("Předložím Nibovi banditský doklad.", "confront_ledger"),
        ("I'll confront Nib with the bandit ledger.", "confront_ledger"),
        ("Chci po něm 5 gp odškodné.", "demand_gold"),
        ("Demand 5 gp compensation from Nib.", "demand_gold"),
        ("Vyjednám slevu na léčivý lektvar.", "potion_discount"),
        ("Negotiate a cheaper healing potion with Nib.", "potion_discount"),
        ("Promluvím s Nibem.", "talk_nib"),
        ("Talk to Nib.", "talk_nib"),
        ("Zkusím tu něco udělat.", "ambiguous"),
        ("What should I do about Nib?", "ambiguous"),
        ("travel to The Shrine of the Forgotten", None),
        ("sneak past the bandits", None),
        ("search the junk behind the stalls", None),
        ("prohledej harampádí", None),
        ("trade the ledger for the shrine bell", "ledger_trade_bell"),
        ("Vyměním ledger za zvon.", "ledger_trade_bell"),
        ("demand the bell in exchange for the ledger", "ledger_trade_bell"),
        ("wave the ledger and demand the bell from Nib", "ledger_trade_bell"),
    ],
)
def test_classify_market_approaches_cs_en(phrase, approach):
    assert classify_market_approach(phrase) == approach


def test_lite_maps_ask_bell_and_inspect_when_available():
    _, hero = _hero_at_market(bell_quest_accepted=True)
    pkg = build_scene_package(hero)
    ask = lite_interpret("Zeptám se Niba na ukradený zvon.", pkg, language="cs")
    assert ask is not None
    assert ask.interaction_id == "market.ask_nib_bell"
    assert ask.needs_clarification is False

    inspect = lite_interpret("I'll inspect Nib's stall carefully.", pkg, language="en")
    assert inspect is not None
    assert inspect.interaction_id == "market.inspect_stall"


def test_lite_maps_ledger_bargains_when_evidence_present():
    _, hero = _hero_at_market(bandit_shrine_evidence=True)
    hero.inventory.append("Shrine goods ledger")
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "market.confront_ledger" in ids

    confront = lite_interpret("I'll confront Nib with the bandit ledger.", pkg, language="en")
    assert confront is not None
    assert confront.interaction_id == "market.confront_ledger"

    discount = lite_interpret("Vyjednám slevu na léčivý lektvar.", pkg, language="cs")
    assert discount is not None
    assert discount.interaction_id == "market.ledger_potion_discount"


def test_lite_maps_natural_ledger_trade_phrasing():
    _, hero = _hero_at_market(bandit_shrine_evidence=True, bell_quest_accepted=True)
    hero.inventory.append("Shrine goods ledger")
    pkg = build_scene_package(hero)
    trade = lite_interpret("trade the ledger for the shrine bell", pkg, language="en")
    assert trade is not None
    assert trade.interaction_id == "market.ledger_trade_bell"
    assert trade.needs_clarification is False


def test_ask_bell_unavailable_clarifies_without_mutation():
    game, hero = _hero_at_market()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = market_open_intent_proposal("Ask Nib about the shrine bell.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


def test_ambiguous_market_intent_asks_without_mutation():
    game, hero = _hero_at_market(bell_quest_accepted=True)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = market_open_intent_proposal("Zkusím tu něco udělat.", pkg, language="cs")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None
