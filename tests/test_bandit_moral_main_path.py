"""Bandit Camp moral choice visibility + main-path ledger clarity."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.moral_choices import try_moral_choice
from app.engine.service import GameEngine

BANDIT = "The Bandit Camp"
MARKET = "The Goblin Market"


def _hero(**flags):
    game = GameEngine()
    hero = game.create_character(1, "Path", "human", "fighter")
    hero.location = BANDIT
    hero.quest_flags.update(flags)
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_evidence_keeps_unresolved_moral_chips():
    _, hero = _hero(bandit_shrine_evidence=True)
    pkg = build_scene_package(hero)
    ids = _ids(pkg)
    assert "bandit.help_wounded" in ids
    assert "bandit.refuse_wounded" in ids
    assert "bandit.return_with_ledger" in ids
    assert "crypt.inspect_sarcophagus" not in ids


def test_refuse_chip_action_sets_refused_flag():
    _, hero = _hero(bandit_bounty_read=True)
    pkg = build_scene_package(hero)
    action = next(s["action"] for s in pkg["ui_suggestions"] if s["interaction_id"] == "bandit.refuse_wounded")
    outcome = try_moral_choice(hero, action)
    assert outcome is not None
    accepted, _msg, changed = outcome
    assert accepted is False and changed
    assert hero.quest_flags.get("mc_refused_bandit")
    assert hero.quest_flags.get("mc_wounded_bandit_seen")
    pkg2 = build_scene_package(hero)
    assert "bandit.help_wounded" not in _ids(pkg2)
    assert "bandit.refuse_wounded" not in _ids(pkg2)


def test_travel_to_market_does_not_refuse_bandit():
    game, hero = _hero(bandit_shrine_evidence=True)
    result, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert result.state_changed
    assert hero.location == MARKET
    assert not hero.quest_flags.get("mc_refused_bandit")
    assert not hero.quest_flags.get("mc_wounded_bandit_seen")


def test_bare_leave_does_not_refuse_bandit():
    _, hero = _hero(bandit_bounty_read=True)
    assert try_moral_choice(hero, "leave the camp") is None
    assert not hero.quest_flags.get("mc_refused_bandit")


def test_ledger_chip_dedupes_generic_market_travel():
    _, hero = _hero(bandit_shrine_evidence=True, mc_wounded_bandit_seen=True, mc_refused_bandit=True)
    pkg = build_scene_package(hero)
    ids = _ids(pkg)
    assert "bandit.return_with_ledger" in ids
    # Injected travel.to_goblin_market must not duplicate the same action text.
    market_actions = [
        s["action"] for s in pkg["ui_suggestions"] if "Goblin Market" in s["action"]
    ]
    assert len(market_actions) == 1
    assert market_actions[0].casefold() == "travel to the goblin market"
