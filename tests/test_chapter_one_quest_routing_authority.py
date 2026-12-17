"""Master queue item 19 — engine authority for Continue / Map / Quests quest routing."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.director.chapter_one_catalog import build_quest_context
from app.engine.quests import (
    CHAPTER_ONE_STEPS,
    CONTINUATION_STEPS,
    completed_chapter_one_step_ids,
    main_quest_step_id,
    quest_catalog,
    quest_step_is_complete,
    quest_step_is_open,
)

REPO = Path(__file__).resolve().parents[1]
FE_STEPS_JSON = REPO / "frontend" / "src" / "game" / "chapterOneQuestSteps.json"


def test_frontend_chapter_one_quest_steps_match_catalog():
    payload = json.loads(FE_STEPS_JSON.read_text(encoding="utf-8"))
    catalog_steps = quest_catalog()["campaigns"][0]["steps"]
    assert payload == catalog_steps
    spine = CHAPTER_ONE_STEPS + CONTINUATION_STEPS
    assert [row["id"] for row in payload] == [step.id for step in spine]


@pytest.mark.parametrize(
    "flags,expected_next",
    [
        ({}, "bell_quest_accepted"),
        ({"bell_quest_accepted": True, "bell_found": True}, "bell_quest_complete"),
        (
            {
                "bell_quest_accepted": True,
                "bell_acquired": True,
                "bell_quest_complete": True,
            },
            "vault_hint_given",
        ),
        ({"chapter_one_complete": True}, "caldus_warden_victory_reported"),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
            },
            "green_hand_quest_accepted",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
            },
            "green_hand_courier_met",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
            },
            "broken_moon_wharf_known",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
            },
            "broken_moon_wharf_complete",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
            },
            "green_hand_camp_fallout_known",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
            },
            "green_hand_camp_fallout_complete",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
                "green_hand_camp_fallout_complete": True,
            },
            "river_brass_scavenge_known",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
                "green_hand_camp_fallout_complete": True,
                "river_brass_scavenge_known": True,
            },
            "river_brass_scavenge_complete",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
                "green_hand_camp_fallout_complete": True,
                "river_brass_scavenge_known": True,
                "river_brass_scavenge_complete": True,
            },
            "green_hand_coda_ready",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
                "green_hand_camp_fallout_complete": True,
                "river_brass_scavenge_known": True,
                "river_brass_scavenge_complete": True,
                "green_hand_coda_ready": True,
            },
            "green_hand_campaign_complete",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
                "green_hand_camp_fallout_complete": True,
                "river_brass_scavenge_known": True,
                "river_brass_scavenge_complete": True,
                "green_hand_coda_ready": True,
                "green_hand_campaign_complete": True,
                "echo_ward_quest_offered": True,
            },
            "echo_ward_quest_accepted",
        ),
        (
            {
                "chapter_one_complete": True,
                "caldus_warden_victory_reported": True,
                "green_hand_quest_complete": True,
                "green_hand_courier_met": True,
                "green_hand_north_yard_known": True,
                "green_hand_adventure_complete": True,
                "broken_moon_wharf_known": True,
                "broken_moon_wharf_complete": True,
                "green_hand_camp_fallout_known": True,
                "green_hand_camp_fallout_complete": True,
                "river_brass_scavenge_known": True,
                "river_brass_scavenge_complete": True,
                "green_hand_coda_ready": True,
                "green_hand_campaign_complete": True,
                "echo_ward_quest_offered": True,
                "echo_ward_quest_accepted": True,
                "echo_ward_complete": True,
            },
            None,
        ),
    ],
)
def test_main_quest_step_id_matches_quest_context(flags, expected_next):
    assert main_quest_step_id(flags) == expected_next
    ctx = build_quest_context(_flags_hero(flags))
    assert ctx["main_quest_step_id"] == expected_next
    if expected_next is None:
        spine = CHAPTER_ONE_STEPS + CONTINUATION_STEPS
        assert ctx["completed_step_ids"] == [step.id for step in spine]
    elif expected_next in {step.id for step in CHAPTER_ONE_STEPS}:
        assert expected_next not in ctx["completed_step_ids"]
    else:
        # Continuation steps sit after Chapter One coda — Ch1 steps stay complete.
        assert "caldus_warden_victory_reported" in ctx["completed_step_ids"]


@pytest.mark.parametrize(
    "flags",
    [
        {},
        {"bell_quest_accepted": True},
        {"bell_quest_accepted": True, "bell_found": True},
        {"bell_quest_accepted": True, "bell_acquired": True, "bell_quest_complete": True},
        {"vault_unlocked": True, "bell_quest_complete": True},
        {"chapter_one_complete": True},
        {"chapter_one_complete": True, "caldus_warden_victory_reported": True},
    ],
)
def test_completed_step_ids_align_with_open_step(flags):
    flags = dict(flags)
    completed = set(completed_chapter_one_step_ids(flags))
    open_id = main_quest_step_id(flags)
    for step in CHAPTER_ONE_STEPS + CONTINUATION_STEPS:
        if step.id == open_id:
            assert step.id not in completed
            assert quest_step_is_open(step.id, flags)
        elif quest_step_is_complete(step.id, flags):
            assert step.id in completed
        else:
            assert not quest_step_is_open(step.id, flags) or step.id != open_id


def _flags_hero(flags: dict[str, bool]):
    from app.engine.service import GameEngine

    hero = GameEngine().create_character(1, "Routing", "human", "fighter")
    hero.quest_flags = dict(flags)
    return hero