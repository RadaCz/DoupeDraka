"""Brass manifests in hand — every stop on the way to Caldus keeps a labeled travel chip."""

from app.director.chapter_one_catalog import build_available_interactions
from app.engine.green_hand_brass_yard import FLAG_ADVENTURE_COMPLETE, FLAG_VEX_EXPOSED
from app.engine.service import GameEngine


def _hero_brass_proof_at(location: str):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.level = 5
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["caldus_warden_victory_reported"] = True
    hero.quest_flags[FLAG_VEX_EXPOSED] = True
    hero.location = location
    return game, hero


def test_market_offers_brass_report_travel_while_proof_pending():
    _game, hero = _hero_brass_proof_at("The Goblin Market")
    by_id = {ix["interaction_id"]: ix for ix in build_available_interactions(hero)}
    assert "brass_yard.report_caldus" in by_id
    assert by_id["brass_yard.report_caldus"]["suggested_action_text"] == (
        "travel to The Shrine of the Forgotten"
    )


def test_brass_yard_still_offers_report_travel():
    _game, hero = _hero_brass_proof_at("The North Brass Yard")
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "brass_yard.report_caldus" in ids


def test_shrine_offers_report_talk_not_brass_travel():
    _game, hero = _hero_brass_proof_at("The Shrine of the Forgotten")
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "shrine.report_brass_manifests" in ids
    assert "brass_yard.report_caldus" not in ids


def test_brass_report_travel_hidden_after_adventure_complete():
    _game, hero = _hero_brass_proof_at("The Goblin Market")
    hero.quest_flags[FLAG_ADVENTURE_COMPLETE] = True
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "brass_yard.report_caldus" not in ids