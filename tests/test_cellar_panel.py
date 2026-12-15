"""DM-2A — Whispering Cellar stone panel puzzle."""

import copy
from dataclasses import asdict

import pytest

from app.db import decode_character_state, encode_character_state
from app.director.aliases import match_interaction_ids
from app.director.chapter_one_catalog import CELLAR
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.models import StructuredActionProposal
from app.director.scene_package import build_scene_package
from app.engine.cellar_passage import (
    DEX_DC,
    FLAG_LORE_XP,
    FLAG_NOISE,
    FLAG_OPENED,
    LORE_XP,
    STR_DC,
    cellar_panel_attempt_flag,
    try_cellar_panel_action,
)
from app.director.chapter_one_scenes import SHRINE
from app.engine.discoveries import clue_flag, location_slug, track_flag, try_focused_inspect
from app.engine.locations import LOCATIONS
from app.engine.models import CharacterState, RollResult
from app.engine.moral_choices import get_moral_choice_for_location
from app.engine.service import GameEngine
from app.settings import get_settings


def _hero(game: GameEngine | None = None):
    game = game or GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = CELLAR
    return game, hero


def _mark_panel(hero) -> None:
    hero.quest_flags["cellar_panel_marked"] = True


def test_clue_discovery_sets_panel_marked():
    _, hero = _hero()
    slug = location_slug(CELLAR)
    from app.engine.discoveries import exploration_discovery_message

    msg, changed = exploration_discovery_message(hero, kind="clue")
    assert changed
    assert hero.quest_flags["cellar_panel_marked"]
    assert hero.quest_flags[clue_flag(slug)]


def test_class_panel_approaches_available_before_inspect():
    _, hero = _hero()
    pkg = build_scene_package(hero)
    assert pkg
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    # First actionable beat: force/dex are live; inspect is optional deepen.
    assert "cellar.panel_force" in ids
    assert "cellar.panel_dex" in ids
    assert "cellar.inspect_panel" in ids
    result = try_focused_inspect(hero, "inspect the stone panel")
    assert result and result.state_changed
    pkg2 = build_scene_package(hero)
    ids2 = {i["interaction_id"] for i in pkg2["interactions"]}
    assert "cellar.panel_force" in ids2
    assert "cellar.panel_dex" in ids2
    assert "cellar.inspect_panel" not in ids2


def test_strength_path_uses_dc_14(monkeypatch):
    game, hero = _hero()
    _mark_panel(hero)
    calls: list[tuple[str, int]] = []

    def _capture(_character, skill, dc, **kwargs):
        calls.append((skill, dc))
        return game.roll("1d20", 10), True, ""

    monkeypatch.setattr(game, "skill_check", _capture)
    result = try_cellar_panel_action(game, hero, "force open the stone panel", game._level_up)
    assert result
    assert calls == [("Athletics", STR_DC)]
    assert hero.quest_flags[FLAG_OPENED]
    assert hero.quest_flags[FLAG_NOISE]


def test_dexterity_path_uses_dc_12(monkeypatch):
    game, hero = _hero()
    _mark_panel(hero)
    calls: list[tuple[str, int]] = []

    def _capture(_character, skill, dc, **kwargs):
        calls.append((skill, dc))
        return game.roll("1d20", 10), True, ""

    monkeypatch.setattr(game, "skill_check", _capture)
    result = try_cellar_panel_action(game, hero, "work the panel mechanism", game._level_up)
    assert result
    assert calls == [("Dexterity", DEX_DC)]
    assert hero.quest_flags[FLAG_OPENED]
    assert not hero.quest_flags.get(FLAG_NOISE)


def test_track_recall_requires_track_flag():
    game, hero = _hero()
    _mark_panel(hero)
    result = try_cellar_panel_action(game, hero, "use the tracks to open the panel", game._level_up)
    assert result and "tracks" in result.events[-1].casefold()
    assert not hero.quest_flags.get(FLAG_OPENED)

    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    result2 = try_cellar_panel_action(game, hero, "use the tracks to open the panel", game._level_up)
    assert result2 and result2.state_changed
    assert hero.quest_flags[FLAG_OPENED]
    assert "check:" not in " ".join(result2.events).casefold()


def test_failed_check_does_not_open_or_award_xp(monkeypatch):
    game, hero = _hero()
    _mark_panel(hero)
    xp_before = hero.xp

    def _fail(_character, skill, dc, **kwargs):
        return game.roll("1d20", -5), False, ""

    monkeypatch.setattr(game, "skill_check", _fail)
    result = try_cellar_panel_action(game, hero, "force open the stone panel", game._level_up)
    assert result and result.state_changed
    assert not hero.quest_flags.get(FLAG_OPENED)
    assert hero.xp == xp_before
    assert not hero.quest_flags.get(FLAG_LORE_XP)


@pytest.mark.parametrize(
    ("klass", "action", "challenge_id", "interaction_id", "other_interaction"),
    [
        ("fighter", "force open the stone panel", "cellar_panel_force", "cellar.panel_force", "cellar.panel_dex"),
        ("fighter", "work the panel mechanism", "cellar_panel_dex", "cellar.panel_dex", "cellar.panel_force"),
        (
            "rogue",
            "pick the panel with thieves' tools",
            "cellar_panel_thieves_tools",
            "cellar.panel_thieves_tools",
            "cellar.panel_force",
        ),
        (
            "wizard",
            "open the panel with Mage Hand",
            "cellar_panel_mage_hand",
            "cellar.panel_mage_hand",
            "cellar.panel_force",
        ),
        (
            "cleric",
            "open the panel with Guidance",
            "cellar_panel_guidance",
            "cellar.panel_guidance",
            "cellar.panel_force",
        ),
        ("fighter", "pry the stone panel with a dagger", "cellar_panel_pry", None, "cellar.panel_dex"),
    ],
)
def test_failed_cellar_approach_is_spent_across_reload(
    monkeypatch, klass, action, challenge_id, interaction_id, other_interaction
):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", klass)
    hero.location = CELLAR
    hero.quest_flags["cellar_panel_marked"] = True
    if challenge_id == "cellar_panel_pry":
        hero.inventory.append("Dagger")

    rolls = 0

    def fail(_character, _skill, _dc, **_kwargs):
        nonlocal rolls
        rolls += 1
        return RollResult("1d20", (1,), -5, -4), False, ""

    monkeypatch.setattr(game, "skill_check", fail)
    first = try_cellar_panel_action(game, hero, action, game._level_up)
    assert first and first.state_changed
    attempt_flag = cellar_panel_attempt_flag(challenge_id)
    assert attempt_flag
    assert hero.quest_flags[attempt_flag] is True
    assert not hero.quest_flags.get(FLAG_OPENED)

    package = build_scene_package(hero)
    interactions = package["interactions"]
    ids = {row["interaction_id"] for row in interactions}
    if interaction_id:
        assert interaction_id not in ids
    assert other_interaction in ids
    assert "explore.survey" in ids
    risk = next(row["summary"] for row in package["risks"] if row["risk_id"].startswith("cellar_panel_"))
    assert "a miss spends this approach" in risk.casefold()
    assert "noise may draw a threat" in risk.casefold()
    assert "survey to find a way in without a roll" in risk.casefold()

    reloaded = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    repeated = try_cellar_panel_action(game, reloaded, action, game._level_up)
    assert repeated and not repeated.state_changed
    assert rolls == 1, "repeating a failed approach must not grant a free reroll"
    assert "spent" in repeated.events[0].casefold()
    assert "survey" in repeated.events[0].casefold()


def test_spent_approach_points_to_persisted_no_roll_track_route(monkeypatch):
    game, hero = _hero()
    _mark_panel(hero)

    def fail(_character, _skill, _dc, **_kwargs):
        return RollResult("1d20", (1,), -5, -4), False, ""

    monkeypatch.setattr(game, "skill_check", fail)
    first = try_cellar_panel_action(game, hero, "force open the stone panel", game._level_up)
    assert first and hero.quest_flags.get(cellar_panel_attempt_flag("cellar_panel_force"))

    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    package = build_scene_package(hero)
    risk = next(row["summary"] for row in package["risks"] if row["risk_id"].startswith("cellar_panel_"))
    assert "a miss spends this approach" in risk.casefold()
    assert "tracks show a way in without a roll" in risk.casefold()
    assert "survey to find" not in risk.casefold()
    repeated = try_cellar_panel_action(game, hero, "force open the stone panel", game._level_up)
    assert repeated and "use the cellar tracks" in repeated.events[0].casefold()
    assert "cellar.panel_recall" in {
        row["interaction_id"] for row in build_scene_package(hero)["interactions"]
    }
    opened = try_cellar_panel_action(game, hero, "use the tracks to open the panel", game._level_up)
    assert opened and opened.state_changed
    assert hero.quest_flags.get(FLAG_OPENED)


def test_success_awards_xp_once(monkeypatch):
    game, hero = _hero()
    _mark_panel(hero)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True

    first = try_cellar_panel_action(game, hero, "use the tracks to open the panel", game._level_up)
    assert first and first.state_changed
    xp_after = hero.xp
    assert xp_after >= LORE_XP
    second = try_cellar_panel_action(game, hero, "force open the stone panel", game._level_up)
    assert second and not second.state_changed
    assert hero.xp == xp_after


def test_persist_opened_flag_via_save_roundtrip():
    game, hero = _hero()
    _mark_panel(hero)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    try_cellar_panel_action(game, hero, "use the tracks to open the panel", game._level_up)
    blob = encode_character_state(asdict(hero))
    reloaded = CharacterState(**decode_character_state(blob))
    assert reloaded.quest_flags.get(FLAG_OPENED)


def test_no_fake_location_edges():
    cellar = LOCATIONS[CELLAR]
    assert "The Sunken Corridor" in cellar.connections
    assert len(cellar.connections) == 1


def test_travel_to_corridor_still_works():
    game, hero = _hero()
    _mark_panel(hero)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    try_cellar_panel_action(game, hero, "use the tracks to open the panel", game._level_up)
    result, _ = game.resolve_action(hero, "travel to The Sunken Corridor", None)
    assert hero.location == "The Sunken Corridor"
    assert any("travel" in e.casefold() or "corridor" in e.casefold() for e in result.events)


@pytest.mark.parametrize(
    "phrase,expected_id,mark_panel",
    [
        ("inspect the stone panel", "cellar.inspect_panel", False),
        ("Prohlednout kamennou desku", "cellar.inspect_panel", False),
        ("I try to pry the panel open", "cellar.panel_force", True),
        ("Zatlačím na kamennou desku", "cellar.panel_force", True),
        ("examine the pins and release the mechanism", "cellar.panel_dex", True),
        ("Jemně pojistky na panelu", "cellar.panel_dex", True),
    ],
)
def test_lite_maps_cellar_phrases(phrase, expected_id, mark_panel):
    _, hero = _hero()
    if mark_panel:
        _mark_panel(hero)
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg)
    assert proposal and proposal.interaction_id == expected_id


def test_lite_recall_requires_track_in_package():
    _, hero = _hero()
    _mark_panel(hero)
    pkg = build_scene_package(hero)
    assert "cellar.panel_recall" not in {i["interaction_id"] for i in pkg["interactions"]}
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    pkg2 = build_scene_package(hero)
    allowed = [i["interaction_id"] for i in pkg2["interactions"]]
    hits = match_interaction_ids("study the tracks and work out how the panel opens", allowed)
    assert hits and hits[0][0] == "cellar.panel_recall"


@pytest.mark.asyncio
async def test_normal_maps_only_allowed_interaction(monkeypatch):
    _, hero = _hero()
    _mark_panel(hero)

    async def _good(_text, package, *, settings):
        allowed = {i["interaction_id"] for i in package["interactions"]}
        assert "cellar.panel_force" in allowed
        return StructuredActionProposal(
            interaction_id="cellar.panel_force",
            normalized_action="force open the stone panel",
            confidence=0.9,
        )

    async def _bad(_text, package, *, settings):
        return StructuredActionProposal(
            interaction_id="cellar.fake_panel",
            normalized_action="open panel magically",
            confidence=0.9,
        )

    monkeypatch.setattr("app.director.interpret.interpret_with_llm", _bad)
    result_bad = await interpret_player_text(
        "mysteriously open the wall",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )
    assert result_bad.kind in ("unsupported", "narrative", "passthrough")

    monkeypatch.setattr("app.director.interpret.interpret_with_llm", _good)
    result_ok = await interpret_player_text(
        "I pry the stone panel with all my might",
        hero,
        narration_tier="normal",
        settings=get_settings(),
        language="en",
    )
    assert result_ok.kind == "normalized"
    assert result_ok.proposal.interaction_id == "cellar.panel_force"


@pytest.mark.asyncio
async def test_narrative_fallback_does_not_mutate_state():
    game, hero = _hero()
    flags_before = copy.deepcopy(dict(hero.quest_flags))
    xp_before = hero.xp
    result = await interpret_player_text(
        "whisper poetry to the mushrooms",
        hero,
        narration_tier="lite",
        settings=get_settings(),
    )
    assert result.kind == "narrative"
    assert hero.quest_flags == flags_before
    assert hero.xp == xp_before


def test_moral_choice_surface_unchanged():
    choice = get_moral_choice_for_location(SHRINE)
    assert choice and choice.flag_key == "mc_altar_seen"


def test_quest_travel_resolution_intact():
    game, hero = _hero()
    result, _ = game.resolve_action(hero, "travel to The Sunken Corridor", None)
    assert hero.location == "The Sunken Corridor"
    assert result.state_changed
