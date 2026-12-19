"""ScenePackage ui_suggestions carry engine pay prices (no frontend literals)."""

from app.director.scene_package import build_scene_package
from app.engine.green_hand_arc import (
    FLAG_QUEST_ACCEPTED,
    FLAG_TOLL_PERSUADE_FAILED,
)
from app.engine.models import CharacterState
from app.engine.service import GameEngine


def _hero_at_landing(*, gold: int, flags: dict) -> CharacterState:
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = "The Moonbroken Landing"
    hero.gold = gold
    hero.quest_flags.update(flags)
    return hero


def test_pay_toll_chip_marks_unaffordable_when_purse_short():
    hero = _hero_at_landing(
        gold=2,
        flags={
            FLAG_QUEST_ACCEPTED: True,
            FLAG_TOLL_PERSUADE_FAILED: True,
            "moonbroken_landing_surveyed": True,
        },
    )
    pkg = build_scene_package(hero)
    assert pkg is not None
    pay = next(
        s for s in pkg["ui_suggestions"] if s["interaction_id"] == "landing.pay_toll"
    )
    assert pay["price_gp"] == 8
    assert pay["afford"] is False