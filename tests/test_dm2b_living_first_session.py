"""DM-2B — living first-session NPC dialogue and ScenePackage access."""

import copy

import pytest

from app.director.chapter_one_catalog import CORRIDOR, MARKET, SHRINE
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.models import StructuredActionProposal
from app.director.scene_package import build_scene_package
from app.db import decode_character_state, encode_character_state
from app.engine.discoveries import clue_flag, location_slug
from app.engine.models import CharacterState
from app.engine.service import GameEngine
from app.settings import get_settings


def _hero(location: str):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = location
    return game, hero


def test_mara_in_scene_package_with_talk():
    _, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    assert pkg is not None
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "corridor.talk_mara" in ids
    npcs = pkg["npcs_present"]
    mara = next(n for n in npcs if n["npc_id"] == "mara")
    assert mara["talk_available"] is True


def test_mara_talk_persists_and_bandit_followup():
    game = GameEngine()
    hero = game.create_character(1, "Walker", "human", "fighter")
    hero.location = CORRIDOR
    first, _ = game.resolve_action(hero, "talk to Mara", None)
    assert first.state_changed
    assert hero.quest_flags.get("mara_warned")
    hero.quest_flags["bandit_shrine_evidence"] = True
    second, _ = game.resolve_action(hero, "talk to Mara", None)
    assert not second.state_changed
    assert any("bandit" in e.casefold() for e in second.events)


def test_caldus_acknowledges_altar_and_bell_in_pack():
    game, hero = _hero(SHRINE)
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["mc_respected_altar"] = True
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("pilgrims" in e.casefold() or "offering" in e.casefold() for e in result.events)

    hero.quest_flags["bell_acquired"] = True
    hero.hp = max(1, hero.max_hp - 3)
    with_bell, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("bell" in e.casefold() for e in with_bell.events)


def test_shrine_ui_always_offers_general_caldus_talk():
    _, hero = _hero(SHRINE)
    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    ui_ids = {s["interaction_id"] for s in pkg["ui_suggestions"]}
    assert "shrine.speak_caldus" in ui_ids


def test_caldus_repeat_talk_no_duplicate_quest():
    game, hero = _hero(SHRINE)
    hero.quest_flags["bell_quest_accepted"] = True
    first, _ = game.resolve_action(hero, "talk to Caldus", None)
    second, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert not first.state_changed
    assert not second.state_changed


def test_nib_rumor_vs_sanction_lines():
    game, hero = _hero(MARKET)
    rumor, _ = game.resolve_action(hero, "talk to Nib", None)
    hero.quest_flags["bell_market_rumor"] = True
    again, _ = game.resolve_action(hero, "talk to Nib", None)
    assert "caldus" in again.events[0].casefold()
    assert "rumor" in rumor.events[0].casefold() or "sanction" in rumor.events[0].casefold()

    hero.quest_flags["bell_quest_accepted"] = True
    pressed, _ = game.resolve_action(hero, "talk to Nib", None)
    assert any("bell" in e.casefold() for e in pressed.events)


def test_npc_flags_survive_reload():
    game, hero = _hero(CORRIDOR)
    game.resolve_action(hero, "talk to Mara", None)
    from dataclasses import asdict

    from app.db import encode_character_state

    blob = encode_character_state(asdict(hero))
    reloaded = CharacterState(**decode_character_state(blob))
    assert reloaded.quest_flags.get("mara_warned")


@pytest.mark.parametrize(
    "phrase,location,interaction_id",
    [
        ("talk to Mara", CORRIDOR, "corridor.talk_mara"),
        ("Promluvím s Marou", CORRIDOR, "corridor.talk_mara"),
        # Fresh shrine hides speak_caldus in favor of the active bell quest talk.
        ("talk to Caldus", SHRINE, "shrine.talk_caldus_bell"),
        ("talk to Nib", MARKET, "market.speak_nib"),
    ],
)
def test_lite_maps_npc_talk(phrase, location, interaction_id):
    _, hero = _hero(location)
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg)
    assert proposal and proposal.interaction_id == interaction_id
    assert proposal.interaction_id in {i["interaction_id"] for i in pkg["interactions"]}
    assert not proposal.narrative_only


@pytest.mark.asyncio
async def test_normal_rejects_unknown_npc_interaction(monkeypatch):
    _, hero = _hero(CORRIDOR)

    async def _bad(_text, package, *, settings):
        return StructuredActionProposal(
            interaction_id="corridor.fake_mara",
            normalized_action="hug Mara magically",
            confidence=0.9,
        )

    monkeypatch.setattr("app.director.interpret.interpret_with_llm", _bad)
    result = await interpret_player_text(
        "mysterious mara magic",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )
    assert result.kind in ("unsupported", "narrative", "passthrough")


@pytest.mark.asyncio
async def test_narrative_fallback_leaves_flags():
    _, hero = _hero(SHRINE)
    before = copy.deepcopy(dict(hero.quest_flags))
    result = await interpret_player_text(
        "hum a lullaby to the pillars",
        hero,
        narration_tier="lite",
        settings=get_settings(),
    )
    assert result.kind == "narrative"
    assert hero.quest_flags == before


def test_dm2a_cellar_panel_interaction_still_present():
    _, hero = _hero("The Whispering Cellar")
    pkg = build_scene_package(hero)
    assert "cellar.inspect_panel" in {i["interaction_id"] for i in pkg["interactions"]}