"""DM-4.1 — Mara waterway thread: warning → river challenge → return payoff."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import CORRIDOR, RIVER
from app.director.scene_package import build_scene_package
from app.engine.discoveries import (
    FLAG_RIVER_CHAIN_SECURED,
    FLAG_RIVER_CHAIN_SLIPPED,
    clue_flag,
    location_slug,
    try_focused_inspect,
    try_river_chain_secure,
)
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine


def _hero(location: str = CORRIDOR):
    game = GameEngine()
    hero = game.create_character(1, "Waterwalker", "human", "fighter")
    hero.location = location
    return game, hero


def _pass_athletics(game):
    def _check(_character, skill, dc, **kwargs):
        assert skill == "Athletics"
        return game.roll("1d20", 10), True, ""

    game.skill_check = _check


def _fail_athletics(game):
    def _check(_character, skill, dc, **kwargs):
        assert skill == "Athletics"
        return game.roll("1d20", 1), False, ""

    game.skill_check = _check


def test_mara_warning_via_talk_and_listen_paths():
    game, hero = _hero()
    first, _ = game.resolve_action(hero, "talk to Mara", None)
    assert first.state_changed
    assert hero.quest_flags.get("mara_warned")
    assert hero.quest_flags.get("heard_waterway_danger")
    assert any("underground river" in e.casefold() for e in first.events)

    game2, listener = _hero()
    listen = try_focused_inspect(listener, "listen to the water")
    assert listen and listen.state_changed
    assert listener.quest_flags.get("mara_warned")
    assert any(
        f.get("fact_id") == "warning:mara:waterway_danger" for f in listener.campaign_facts
    )


def test_warning_surfaces_follow_waterway_chip_not_listen_repeat():
    _, hero = _hero()
    hero.quest_flags["mara_warned"] = True
    pkg = build_scene_package(hero)
    assert pkg is not None
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "corridor.follow_waterway" in ids
    assert "corridor.listen_water" not in ids
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "underground river" in facts


def test_river_success_persists_and_is_idempotent():
    game, hero = _hero(RIVER)
    hero.quest_flags[clue_flag(location_slug(RIVER))] = True
    _pass_athletics(game)
    first = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert any(
        f.get("fact_id") == "challenge:river:ferry_chain_secured" for f in hero.campaign_facts
    )
    second = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert second and not second.state_changed


def test_river_failure_sets_slip_without_combat_and_blocks_bare_retry():
    game, hero = _hero(RIVER)
    hero.quest_flags[clue_flag(location_slug(RIVER))] = True
    _fail_athletics(game)
    first = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    assert not hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert not hero.in_combat

    calls = 0
    original = game.skill_check

    def count_failure(*args, **kwargs):
        nonlocal calls
        calls += 1
        return original(*args, **kwargs)

    game.skill_check = count_failure
    second = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert second and not second.state_changed
    assert "Athletics approach is spent" in second.events[0]
    assert calls == 0


def test_mara_acknowledges_secured_and_slipped_outcomes():
    game, hero = _hero()
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags[FLAG_RIVER_CHAIN_SECURED] = True
    secured, _ = game.resolve_action(hero, "talk to Mara", None)
    assert not secured.state_changed
    joined = " ".join(secured.events).casefold()
    assert "ferry" in joined or "crypt" in joined

    game2, wet = _hero()
    wet.quest_flags["mara_warned"] = True
    wet.quest_flags[FLAG_RIVER_CHAIN_SLIPPED] = True
    slipped, _ = game2.resolve_action(wet, "talk to Mara", None)
    assert any("chain" in e.casefold() or "ferry" in e.casefold() for e in slipped.events)


def test_scene_package_matches_river_states():
    _, hero = _hero(RIVER)
    pkg = build_scene_package(hero)
    assert "river.inspect_chain" in {i["interaction_id"] for i in pkg["interactions"]}

    hero.quest_flags[clue_flag(location_slug(RIVER))] = True
    pkg2 = build_scene_package(hero)
    ids2 = {i["interaction_id"] for i in pkg2["interactions"]}
    assert "river.secure_chain" in ids2
    assert "river.inspect_chain" not in ids2

    hero.quest_flags[FLAG_RIVER_CHAIN_SECURED] = True
    pkg3 = build_scene_package(hero)
    ids3 = {i["interaction_id"] for i in pkg3["interactions"]}
    assert "river.travel_crypt" in ids3
    assert "river.secure_chain" not in ids3


def test_full_thread_serialize_reload_preserves_outcome():
    game, hero = _hero()
    game.resolve_action(hero, "talk to Mara", None)
    assert hero.quest_flags.get("mara_warned")

    hero.location = RIVER
    inspect = try_focused_inspect(hero, "inspect the broken ferry chain")
    assert inspect and inspect.state_changed
    _pass_athletics(game)
    secure = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert secure and hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert any(
        f.get("fact_id") == "challenge:river:ferry_chain_secured"
        for f in restored.campaign_facts
    )

    restored.location = CORRIDOR
    pkg = build_scene_package(restored)
    assert "corridor.follow_waterway" not in {i["interaction_id"] for i in pkg["interactions"]}
    recall = recall_campaign_facts(restored, location=CORRIDOR, npc_id="mara")
    assert any(r["fact_id"] == "challenge:river:ferry_chain_secured" for r in recall)

    game2 = GameEngine()
    result, _ = game2.resolve_action(restored, "talk to Mara", None)
    assert any("crypt" in e.casefold() or "ferry" in e.casefold() for e in result.events)


def test_bandit_followup_still_present_after_warning():
    game, hero = _hero()
    game.resolve_action(hero, "talk to Mara", None)
    hero.quest_flags["bandit_shrine_evidence"] = True
    again, _ = game.resolve_action(hero, "Ask Mara what she remembers", None)
    assert any("bandit" in e.casefold() for e in again.events)
