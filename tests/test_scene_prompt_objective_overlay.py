"""Engine objective_hint overlays consumed by frontend scenePrompt (no FE flag trees)."""

from __future__ import annotations

from app.engine.quests import chapter_one_objective_overlay
from app.engine.service import GameEngine

_SHRINE = "The Shrine of the Forgotten"


def _hero(flags: dict[str, bool], location: str):
    hero = GameEngine().create_character(1, "Prompt", "human", "fighter")
    hero.quest_flags = dict(flags)
    hero.location = location
    return hero


def test_chapter_coda_objective_at_shrine():
    hero = _hero(
        {"chapter_one_complete": True, "caldus_warden_victory_reported": False},
        _SHRINE,
    )
    overlay = chapter_one_objective_overlay(hero)
    assert "Bell Warden fell" in overlay["objective_hint"]
    assert overlay["objective_location"] == _SHRINE


def test_bell_acquired_objective_at_market_before_nib_roll():
    hero = _hero({"bell_quest_accepted": True}, "The Goblin Market")
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Obtain the bell from Nib"
    assert overlay["objective_location"] == "The Goblin Market"
    assert "Nib" in overlay["objective_hint"]


def test_return_bell_objective_after_nib_handoff():
    hero = _hero(
        {
            "bell_quest_accepted": True,
            "bell_acquired": True,
            "bell_found": True,
        },
        "The Goblin Market",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Return the bell to Caldus"
    assert overlay["objective_location"] == "The Shrine of the Forgotten"
    assert "shrine" in overlay["objective_hint"].casefold()


def test_vault_hint_objective_after_bell_returned():
    hero = _hero(
        {
            "bell_quest_accepted": True,
            "bell_quest_complete": True,
            "bell_acquired": True,
        },
        _SHRINE,
    )
    overlay = chapter_one_objective_overlay(hero)
    assert "Vault of Echoes" in overlay["objective_label"]
    assert overlay["objective_location"] == _SHRINE


def test_bell_warden_hint_after_carving_studied_off_pit():
    hero = _hero(
        {
            "bell_quest_accepted": True,
            "bell_acquired": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
            "vault_first_descent_story_awarded": True,
            "pit_toll_carving_studied": True,
        },
        "The Whispering Cellar",
    )
    hero.level = 3
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Defeat the Bell Warden"
    hint = overlay["objective_hint"].casefold()
    assert "study the toll carving" not in hint
    assert "chorus" in hint or "carving" in hint
    assert overlay["objective_location"] == "The Bell Warden's Pit"


def test_bell_warden_objective_at_pit_before_chapter_complete():
    hero = _hero(
        {
            "bell_quest_accepted": True,
            "bell_acquired": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
            "vault_first_descent_story_awarded": True,
        },
        "The Bell Warden's Pit",
    )
    hero.level = 3
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Defeat the Bell Warden"
    assert "toll carving" in overlay["objective_hint"].casefold()
    assert overlay["objective_location"] == "The Bell Warden's Pit"


def test_ledger_traded_vault_prep_objective():
    hero = _hero(
        {
            "nib_ledger_traded_for_bell": True,
            "vault_unlocked": True,
            "vault_briefed_bandits": False,
        },
        "The Vault of Echoes",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert "traded the ledger" in overlay["objective_hint"].lower()


def test_green_hand_toll_objective_after_persuade_fails():
    hero = _hero(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "green_hand_quest_accepted": True,
            "green_hand_toll_persuade_failed": True,
        },
        "The Moonbroken Landing",
    )
    hero.gold = 73
    overlay = chapter_one_objective_overlay(hero)
    hint = overlay["objective_hint"].casefold()
    assert "persuade" not in hint
    assert "8 gp" in overlay["objective_hint"]
    assert "steel" in hint or "rope" in hint


def test_echo_ward_objective_at_crypt_does_not_repeat_travel():
    hero = _hero(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_quest_accepted": True,
        },
        "The Forgotten Crypt",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Face the Echo Ward"
    assert "travel to the forgotten crypt" not in overlay["objective_hint"].casefold()
    assert "study" in overlay["objective_hint"].casefold()


def test_green_hand_yard_objective_after_persuade_fails():
    hero = _hero(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "green_hand_quest_accepted": True,
            "green_hand_quest_complete": True,
            "green_hand_courier_met": True,
            "soft_ledger_cut_read": True,
            "green_hand_north_yard_known": True,
            "green_hand_brass_yard_arrived": True,
            "green_hand_vex_persuade_failed": True,
            "green_hand_customer_rate": True,
        },
        "The North Brass Yard",
    )
    hero.gold = 65
    overlay = chapter_one_objective_overlay(hero)
    hint = overlay["objective_hint"].casefold()
    assert "travel to the north brass yard" not in hint
    assert "negotiate" not in hint
    assert "investigate" in hint
    assert "12 gp" in overlay["objective_hint"]


def test_echo_bind_pilgrim_hush_objective_before_soft_ledger():
    hero = _hero(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "echo_ward_bound": True,
            "echo_charm_shrine_blessing": True,
        },
        _SHRINE,
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Carry the pilgrim hush-sign"
    assert "Soft Ledger" in overlay["objective_hint"]


def test_echo_bind_pilgrim_hush_objective_after_soft_ledger():
    hero = _hero(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "echo_ward_bound": True,
            "echo_charm_shrine_blessing": True,
            "echo_pilgrim_hush_used": True,
            "soft_ledger_pilgrim_door": True,
        },
        "The Soft Ledger Cut",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Ask Mara about the pilgrim pier"
    assert "Sunken Corridor" in overlay["objective_hint"]


def test_echo_bind_deeper_pulse_objective_after_pier_tip():
    hero = _hero(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "echo_ward_bound": True,
            "echo_charm_shrine_blessing": True,
            "echo_pilgrim_hush_used": True,
            "soft_ledger_pilgrim_door": True,
            "mara_pilgrim_pier_tip": True,
        },
        "The Sunken Corridor",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Ask Mara about the deeper pulse"
    assert "silt-heart" in overlay["objective_hint"]


def test_waterway_fence_line_objective_after_pilgrim_watch():
    hero = _hero(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "silt_heart_echo_settled": True,
            "waterway_river_ledger_closed": True,
            "waterway_pilgrim_watch_complete": True,
        },
        "The Sunken Corridor",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Hear the market fence line"
    assert "Goblin Market" in overlay["objective_hint"]
    assert overlay["objective_location"] == "The Goblin Market"


def test_echo_bind_silt_pulse_objective_after_attune():
    hero = _hero(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "echo_ward_bound": True,
            "waterway_silt_heart_named": True,
            "river_brass_scavenge_complete": True,
            "silt_heart_echo_attuned": True,
        },
        "The Underground River",
    )
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Answer the silt-heart pulse"
    assert "You caught the rhythm" in overlay["objective_hint"]
    assert "Listen at the ferry stones" not in overlay["objective_hint"]
