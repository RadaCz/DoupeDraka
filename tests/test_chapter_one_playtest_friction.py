"""Friction probes on Chapter One transitions — NL phrasing, chips, accidental triggers."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS
from app.engine.service import GameEngine

MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"
BANDIT = "The Bandit Camp"
LEDGER = "Shrine goods ledger"


def _ids(hero) -> set[str]:
    return {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}


def _ledger_ready(**extra):
    game = GameEngine()
    hero = game.create_character(1, "Friction", "human", "fighter")
    hero.location = MARKET
    hero.quest_flags.update(
        {
            "bandit_shrine_evidence": True,
            "bell_quest_complete": True,
            "vault_unlocked": True,
            "vault_hint_given": True,
            **extra,
        }
    )
    hero.inventory.append(LEDGER)
    return game, hero


def test_nl_caldus_ledger_phrasing_variants():
    phrases = (
        "talk to Caldus about the bandit ledger",
        "show Caldus the ledger",
        "I present the Shrine goods ledger to Caldus",
        "tell Caldus about the stolen shrine goods",
    )
    for phrase in phrases:
        game, hero = _ledger_ready()
        hero.location = SHRINE
        result, _ = game.resolve_action(hero, phrase, None)
        assert result.state_changed, f"failed for: {phrase!r} events={result.events}"
        assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS), phrase


def test_travel_keywords_do_not_refuse_bandit():
    for phrase in (
        "travel to The Goblin Market",
        "go to The Goblin Market",
        "leave for The Goblin Market",
    ):
        game2 = GameEngine()
        h = game2.create_character(1, "T", "human", "fighter")
        h.location = BANDIT
        h.quest_flags["bandit_bounty_read"] = True
        h.quest_flags["bandit_shrine_evidence"] = True
        h.inventory.append(LEDGER)
        result, _ = game2.resolve_action(h, phrase, None)
        assert not h.quest_flags.get("mc_refused_bandit"), phrase
        assert h.location == MARKET, (phrase, result.events)
        assert result.state_changed, (phrase, result.events)


def test_explore_does_not_consume_bandit_moral():
    game = GameEngine()
    hero = game.create_character(1, "Looker", "human", "fighter")
    hero.location = BANDIT
    hero.quest_flags["bandit_bounty_read"] = True
    hero.quest_flags["bandit_shrine_evidence"] = True
    before = dict(hero.quest_flags)
    game.resolve_action(hero, "explore", None)
    assert hero.quest_flags.get("mc_wounded_bandit_seen") is None or not hero.quest_flags.get(
        "mc_wounded_bandit_seen"
    )
    assert not hero.quest_flags.get("mc_helped_bandit")
    assert not hero.quest_flags.get("mc_refused_bandit")
    assert hero.quest_flags.get("bandit_shrine_evidence") == before.get("bandit_shrine_evidence")


def test_market_chips_coexist_before_nib_and_collapse_after():
    _, hero = _ledger_ready()
    ids = _ids(hero)
    assert "market.confront_ledger" in ids
    assert "market.take_ledger_to_shrine" in ids

    game, hero = _ledger_ready()
    game.resolve_action(hero, "demand 5 gp compensation from Nib for the ledger", None)
    ids2 = _ids(hero)
    assert "market.confront_ledger" not in ids2
    assert "market.take_ledger_to_shrine" in ids2


def test_cellar_opening_offers_corridor_guidance():
    game = GameEngine()
    hero = game.create_character(1, "Fresh", "human", "fighter")
    assert hero.location == "The Whispering Cellar"
    pkg = build_scene_package(hero)
    assert pkg is not None
    ids = {s["interaction_id"] for s in pkg["ui_suggestions"]}
    assert "travel.to_sunken_corridor" in ids
    assert "cellar.inspect_panel" in ids
    assert any(
        "travel to the sunken corridor" in (s.get("action") or "").casefold()
        for s in pkg["ui_suggestions"]
    )


def test_vault_unlocked_without_prep_still_offers_pit_when_leveled():
    game = GameEngine()
    hero = game.create_character(1, "Rush", "human", "fighter")
    hero.level = 3
    hero.location = "The Bell Warden's Pit"
    hero.quest_flags["vault_unlocked"] = True
    pkg = build_scene_package(hero)
    assert any(i["interaction_id"] == "pit.attack_warden" for i in pkg["interactions"])
    risk = next(r for r in pkg["risks"] if r["risk_id"] == "pit_bell_warden_fight")
    assert "optional" in risk["summary"].casefold() or "no special" in risk["summary"].casefold() or "level 3" in risk["summary"].casefold()
