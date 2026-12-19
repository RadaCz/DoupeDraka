"""State-aware atmosphere for Green Hand continuation hubs."""

from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.service import GameEngine
import random


def _hero(location: str, **flags):
    game = GameEngine(random.Random(9))
    hero = game.create_character(1, "Scout", "human", "rogue")
    hero.location = location
    hero.quest_flags.update(flags)
    return hero


def test_moonbroken_surveyed_atmosphere_names_toll_rope():
    hero = _hero(
        "The Moonbroken Landing",
        green_hand_quest_accepted=True,
        moonbroken_landing_surveyed=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "toll rope" in line.casefold()
    assert "crooked pier" in line.casefold()


def test_moonbroken_persuade_failed_points_to_gold_or_steel():
    hero = _hero(
        "The Moonbroken Landing",
        green_hand_quest_accepted=True,
        green_hand_toll_persuade_failed=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "gold" in line.casefold() or "steel" in line.casefold()
    assert "persuasion failed" in line.casefold()


def test_soft_ledger_heat_atmosphere_warns_ambush():
    hero = _hero("The Soft Ledger Cut", soft_ledger_cut_heat=True)
    line = location_arrival_atmosphere(hero)
    assert "heat" in line.casefold() or "ambush" in line.casefold()
    assert "north brass" in line.casefold() or "yard" in line.casefold()


def test_brass_yard_alarm_disabled_atmosphere():
    hero = _hero(
        "The North Brass Yard",
        green_hand_north_yard_known=True,
        green_hand_yard_alarm_disabled=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "alarm" in line.casefold() or "chalk" in line.casefold()
    assert "vex" in line.casefold()


def test_wharf_known_atmosphere_names_sera_and_crate():
    hero = _hero("The Broken Moon Wharf", broken_moon_wharf_known=True)
    line = location_arrival_atmosphere(hero)
    assert "sera" in line.casefold()
    assert "crate" in line.casefold() or "warehouse" in line.casefold()