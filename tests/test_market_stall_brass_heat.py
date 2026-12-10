"""Nib's stall inspect → unsanctioned rumor heat + Caldus sanction OPTIONS."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.economy_balance import (
    HEALING_POTION_PRICE_GP,
    MARKET_BRASS_RUMOR_SURCHARGE_GP,
    healing_potion_price_gp,
)
from app.engine.models import CharacterState
from app.engine.service import GameEngine


def _hero(location: str = "The Goblin Market", **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Stall", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_inspect_stall_heats_potions_and_opens_caldus_travel():
    game, hero = _hero()
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP

    result, _ = game.resolve_action(hero, "inspect Nib's stall", None)
    assert result.state_changed
    assert hero.quest_flags.get("bell_market_rumor")
    assert hero.quest_flags.get("disc_clue_goblin_market")
    assert any(
        f.get("fact_id") == "clue:market:nib_stall_brass_rumor"
        for f in (hero.campaign_facts or [])
    )
    assert healing_potion_price_gp(hero.quest_flags) == (
        HEALING_POTION_PRICE_GP + MARKET_BRASS_RUMOR_SURCHARGE_GP
    )
    assert any("heat" in line.casefold() or "caldus" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "market.take_rumor_to_caldus" in ix_ids
    assert any("caldus" in fact.casefold() for fact in pkg["description_facts"])


def test_caldus_sanction_cools_heat_and_persists():
    game, hero = _hero(
        "The Shrine of the Forgotten",
        bell_market_rumor=True,
        disc_clue_goblin_market=True,
    )
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(hero, "disc_clue_goblin_market")
    assert healing_potion_price_gp(hero.quest_flags) == (
        HEALING_POTION_PRICE_GP + MARKET_BRASS_RUMOR_SURCHARGE_GP
    )

    pkg = build_scene_package(hero)
    assert pkg is not None
    talk_ix = next(ix for ix in pkg["interactions"] if ix["interaction_id"] == "shrine.talk_caldus_bell")
    assert "sanction" in talk_ix["label"].casefold() or "brass" in talk_ix["label"].casefold()

    accepted, _ = game.resolve_action(hero, "ask Caldus about the market brass rumor", None)
    assert accepted.state_changed
    assert hero.quest_flags.get("bell_quest_accepted")
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP
    assert any("heat" in line.casefold() or "cool" in line.casefold() for line in accepted.events)

    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    assert healing_potion_price_gp(restored.quest_flags) == HEALING_POTION_PRICE_GP
