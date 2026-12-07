"""Class Hit Dice come from the SRD extract, and a short rest rolls that die.

The PDF is gitignored. CI checks the JSON. When the PDF is on disk, the
extract must match a fresh read. One short rest spends one die. A further
Hit Die is a separate choice, and the pool stops at the character's level.
A long rest regains half that pool, and at least one die.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from app.engine.catalog import CLASSES
from app.engine.class_hit_dice import class_hit_die, hit_dice_regained_on_long_rest
from app.engine.service import GameEngine

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
EXTRACT_PATH = REPO / "data" / "srd" / "srd51_class_hit_dice.json"
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"

CHAPTER_DICE = {
    "fighter": 10,
    "rogue": 8,
    "cleric": 8,
    "wizard": 6,
}


def _load() -> dict:
    return json.loads(EXTRACT_PATH.read_text(encoding="utf-8"))


def test_extract_records_class_hit_dice_and_the_short_rest_rule():
    artifact = _load()
    classes = artifact["classes"]
    assert set(classes) == set(CLASSES)
    for key, spec in CLASSES.items():
        row = classes[key]
        assert row["sides"] == spec.hit_die
        assert row["level_one_hit_points"] == spec.hit_die
        assert row["notation"] == f"1d{spec.hit_die}"
        assert class_hit_die(key) == spec.hit_die
    for key, sides in CHAPTER_DICE.items():
        assert classes[key]["sides"] == sides
    quote = artifact["short_rest"]["quote"]
    assert "rolls the die and adds the character's Constitution modifier" in quote
    assert "spend an additional Hit Die after each roll" in quote
    assert "equal to the character's level" in quote
    assert artifact["short_rest"]["maximum"] == "level"
    assert artifact["short_rest"]["additional_die_after_each_roll"] is True
    long_rest = artifact["long_rest"]
    assert "half of the character's total number of them" in long_rest["quote"]
    assert long_rest["regain_fraction"] == "half"
    assert long_rest["regain_minimum"] == 1
    assert long_rest["example_total"] == 8
    assert long_rest["example_regained"] == 4
    assert artifact["source_pdf"] == "SRD_CC_v5.1.pdf"


def test_checked_in_hit_dice_match_pdf_when_present():
    if not PDF_PATH.is_file():
        pytest.skip("SRD_CC_v5.1.pdf is gitignored and is not in this checkout")
    from scripts.extract_srd51_class_hit_dice import build_artifact

    fresh = build_artifact(PDF_PATH)
    artifact = _load()
    assert fresh["classes"] == artifact["classes"]
    assert fresh["short_rest"] == artifact["short_rest"]
    assert fresh["long_rest"] == artifact["long_rest"]


@pytest.mark.parametrize(
    ("character_class", "sides"),
    list(CHAPTER_DICE.items()),
)
def test_short_rest_rolls_the_extracted_class_hit_die(character_class: str, sides: int):
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Hero", "human", character_class)
    hero.abilities["constitution"] = 14
    hero.max_hp = 40
    hero.hp = 8
    hero.location = "The Whispering Cellar"
    game.rng.randint = lambda _low, high: high
    result, _monster = game.resolve_action(hero, "short rest", None)
    assert result.state_changed
    assert result.rest_facts["hit_die"] == sides
    assert result.rest_facts["hp_restored"] == sides + 2
    assert hero.hp == 8 + sides + 2
    assert any(f"Hit die: 1d{sides} + Constitution." in line for line in result.events)
    assert any("Hit Dice left: 0 of 1." in line for line in result.events)
    again, _monster = game.resolve_action(hero, "short rest", None)
    assert not again.state_changed
    extra, _monster = game.resolve_action(hero, "spend another hit die", None)
    assert not extra.state_changed
    assert hero.hp == 8 + sides + 2
    assert any("No Hit Dice left (0 of 1)." in line for line in extra.events)
    rested, _monster = game.resolve_action(hero, "long rest", None)
    assert rested.state_changed
    assert hero.hit_dice_spent == 0
    assert any("Long rest restores 1 Hit Die. Hit Dice left: 1 of 1." in line for line in rested.events)


def test_another_hit_die_waits_until_the_short_rest():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.abilities["constitution"] = 14
    hero.max_hp = 40
    hero.hp = 8
    hero.location = "The Whispering Cellar"
    early, _monster = game.resolve_action(hero, "spend another hit die", None)
    assert not early.state_changed
    assert hero.hp == 8
    assert any("only at the end of a short rest" in line for line in early.events)


def test_old_short_rest_save_keeps_the_die_spent():
    from dataclasses import asdict

    from app.engine.equipment import load_character_state

    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Hero", "human", "wizard")
    hero.quest_flags["short_rest_since_shelter"] = True
    hero.hit_dice_spent = None
    loaded = load_character_state(asdict(hero))
    assert loaded.hit_dice_spent == 1
    payload = asdict(hero)
    payload.pop("hit_dice_spent")
    loaded = load_character_state(payload)
    assert loaded.hit_dice_spent == 1


def test_long_rest_example_regains_four_of_eight_and_never_more_than_spent():
    assert hit_dice_regained_on_long_rest(8, 8) == 4
    assert hit_dice_regained_on_long_rest(8, 3) == 3
    assert hit_dice_regained_on_long_rest(5, 5) == 2
    assert hit_dice_regained_on_long_rest(1, 1) == 1
    assert hit_dice_regained_on_long_rest(2, 0) == 0


@pytest.mark.parametrize(
    ("character_class", "sides"),
    list(CHAPTER_DICE.items()),
)
def test_level_two_can_spend_another_class_hit_die(character_class: str, sides: int):
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Hero", "human", character_class)
    hero.level = 2
    hero.abilities["constitution"] = 14
    hero.max_hp = 40
    hero.hp = 1
    hero.location = "The Whispering Cellar"
    game.rng.randint = lambda _low, high: high
    first, _monster = game.resolve_action(hero, "short rest", None)
    assert first.state_changed
    assert first.rest_facts["hit_die"] == sides
    assert hero.hp == 1 + sides + 2
    assert any("Hit Dice left: 1 of 2." in line for line in first.events)
    assert any("You can spend another Hit Die." in line for line in first.events)
    second, _monster = game.resolve_action(hero, "spend another hit die", None)
    assert second.state_changed
    assert second.rest_facts["hit_die"] == sides
    assert second.rest_facts["hp_restored"] == sides + 2
    assert hero.hp == 1 + (sides + 2) * 2
    assert any(f"Hit die: 1d{sides} + Constitution." in line for line in second.events)
    assert any("Hit Dice left: 0 of 2." in line for line in second.events)
    third, _monster = game.resolve_action(hero, "spend another hit die", None)
    assert not third.state_changed
    assert hero.hp == 1 + (sides + 2) * 2
    rested, _monster = game.resolve_action(hero, "long rest", None)
    assert rested.state_changed
    assert hero.hit_dice_spent == 1
    assert any("Long rest restores 1 Hit Die. Hit Dice left: 1 of 2." in line for line in rested.events)
