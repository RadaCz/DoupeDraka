"""Open Intent honesty — natural CS/EN refuse scrap pickup at Bandit Camp."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.bandit_moral_aftermath import BLOODSTAINED_IOU_ITEM, FLAG_REFUSE_SCRAP_TAKEN
from app.engine.service import GameEngine

CAMP = "The Bandit Camp"
SEARCH = "bandit.search_refuse_scrap"


def _hero_after_refuse():
    game = GameEngine()
    hero = game.create_character(1, "Refuse Scrap", "human", "rogue")
    hero.location = CAMP
    hero.quest_flags.update(
        {
            "mc_refused_bandit": True,
            "bandit_camp_alerted": True,
        }
    )
    return game, hero


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("search the bloodstained scrap", "en"),
        ("Pick up the bloody IOU scrap", "en"),
        ("Take the bloodstained IOU from the ground", "en"),
        ("Grab the bloody scrap near the wounded runner", "en"),
        ("Seberu zakrvácený úpis", "cs"),
        ("Prohledám scrap na zemi", "cs"),
        ("Zvednu zakrvácený papír", "cs"),
        ("Prohlédnu zakrvácený dluhopis", "cs"),
    ],
)
def test_natural_refuse_scrap_binds(phrase, language):
    _, hero = _hero_after_refuse()
    pkg = build_scene_package(hero)
    assert SEARCH in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == SEARCH
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_natural_refuse_scrap_resolves_iou():
    game, hero = _hero_after_refuse()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Zvednu zakrvácený papír", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == SEARCH
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get(FLAG_REFUSE_SCRAP_TAKEN) is True
    assert any(BLOODSTAINED_IOU_ITEM.casefold() == i.casefold() for i in hero.inventory)


def test_refuse_scrap_absent_without_refuse_flag():
    game = GameEngine()
    hero = game.create_character(1, "No Refuse", "human", "rogue")
    hero.location = CAMP
    pkg = build_scene_package(hero)
    assert SEARCH not in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret("Pick up the bloody IOU scrap", pkg, language="en")
    # Chip absent — must not invent the take path or mutate.
    if proposal is not None and proposal.interaction_id == SEARCH:
        raise AssertionError("refuse scrap must not bind when the chip is absent")
    assert not hero.quest_flags.get(FLAG_REFUSE_SCRAP_TAKEN)
    assert not any(BLOODSTAINED_IOU_ITEM.casefold() == i.casefold() for i in hero.inventory)
