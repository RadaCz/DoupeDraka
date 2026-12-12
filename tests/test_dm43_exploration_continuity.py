"""DM-4.3 — Exhausted-location exploration continuity."""

from __future__ import annotations

from app.director.chapter_one_catalog import MARKET
from app.director.scene_package import build_scene_package
from app.engine.discoveries import (
    clue_flag,
    exhausted_revisit_guidance,
    location_slug,
    primary_discoveries_exhausted,
    track_flag,
)
from app.engine.models import RollResult
from app.engine.service import GameEngine

BANDIT = "The Bandit Camp"
CELLAR = "The Whispering Cellar"
RIVER = "The Underground River"


def _hero(location: str = BANDIT):
    game = GameEngine()
    hero = game.create_character(1, "Continuity", "human", "fighter")
    hero.location = location
    return game, hero


def _exhaust(hero, location: str | None = None):
    loc = location or hero.location
    slug = location_slug(loc)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True


def _roll(total: int):
    def _inner(dice, modifier=0, critical=False):
        return RollResult(dice, (total,), modifier, total + modifier)

    return _inner


def test_primary_discoveries_exhausted_helper():
    _, hero = _hero(CELLAR)
    assert not primary_discoveries_exhausted(hero)
    _exhaust(hero)
    assert primary_discoveries_exhausted(hero)


def test_exhausted_bandit_offers_market_travel_not_only_survey():
    _, hero = _hero(BANDIT)
    _exhaust(hero)
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.quest_flags["bandit_stealth_challenge_done"] = True
    hero.quest_flags["bandit_social_challenge_done"] = True
    pkg = build_scene_package(hero)
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "explore.survey" in ids
    # Labeled ledger return replaces generic travel.to_* for the same Market action.
    assert "bandit.return_with_ledger" in ids or any(i.startswith("travel.to_") for i in ids)
    suggestions = pkg["ui_suggestions"]
    actions = [s["action"] for s in suggestions]
    assert any("Goblin Market" in a for a in actions)
    # Survey must not outrank travel when content is exhausted
    travel = next(s for s in suggestions if "Goblin Market" in s["action"])
    survey = next(s for s in suggestions if s["interaction_id"] == "explore.survey")
    assert travel["priority"] > survey["priority"]


def test_exhausted_revisit_guidance_points_forward():
    _, hero = _hero(BANDIT)
    _exhaust(hero)
    hero.quest_flags["bandit_shrine_evidence"] = True
    text = exhausted_revisit_guidance(hero).casefold()
    assert "nothing new stands out" in text
    assert "market" in text or "goblin" in text


def test_exhausted_explore_keeps_encounter_on_one_but_guides_otherwise():
    game, hero = _hero(CELLAR)
    _exhaust(hero)
    game.roll = _roll(4)
    result, monster = game.resolve_action(hero, f"search {CELLAR}", None)
    assert monster is None
    joined = " ".join(result.events).casefold()
    assert "nothing new stands out" in joined
    assert "corridor" in joined or "panel" in joined

    game2, hero2 = _hero(CELLAR)
    _exhaust(hero2)
    game2.roll = _roll(1)
    _, monster2 = game2.resolve_action(hero2, f"search {CELLAR}", None)
    assert monster2 is not None
    assert hero2.in_combat


def test_negation_blocks_keyword_river_secure():
    game, hero = _hero(RIVER)
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True
    result, _ = game.resolve_action(hero, "don't secure the ferry chain", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("river_chain_secured")
    assert any("decide not" in e.casefold() or "not to" in e.casefold() for e in result.events)


def test_positive_secure_still_works_after_negation_guard():
    game, hero = _hero(RIVER)
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True

    def _pass(_character, skill, dc, **kwargs):
        assert skill == "Athletics"
        return game.roll("1d20", 10), True, ""

    game.skill_check = _pass
    result, _ = game.resolve_action(hero, "secure the ferry chain", None)
    assert result.state_changed
    assert hero.quest_flags.get("river_chain_secured")


def test_completed_chapter_revisit_guidance_follows_report_state():
    for location in ("The Vault of Echoes", "The Bell Warden's Pit", "The Shrine of the Forgotten"):
        _, hero = _hero(location)
        _exhaust(hero)
        hero.quest_flags["chapter_one_complete"] = True
        hero.quest_flags["vault_unlocked"] = True
        hero.inventory.append("Echo shard")
        before = dict(hero.quest_flags)
        pending = exhausted_revisit_guidance(hero).casefold()
        assert "caldus" in pending
        assert "fell" in pending
        assert hero.quest_flags == before
        hero.quest_flags["caldus_warden_victory_reported"] = True
        finished = exhausted_revisit_guidance(hero).casefold()
        assert "optional prep" not in finished
        assert "first descent" not in finished
        assert "level 3" not in finished
        assert "tell him how" not in finished
        assert "echo shard" not in finished
