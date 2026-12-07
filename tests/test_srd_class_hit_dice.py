"""Class Hit Dice come from the SRD extract, and a short rest rolls that die.

The PDF is gitignored. CI checks the JSON. When the PDF is on disk, the
extract must match a fresh read. A short rest still spends one die; the SRD
paragraph also allows further Hit Dice, and that pool is not this commit.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from app.engine.catalog import CLASSES
from app.engine.class_hit_dice import class_hit_die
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
    assert artifact["source_pdf"] == "SRD_CC_v5.1.pdf"


def test_checked_in_hit_dice_match_pdf_when_present():
    if not PDF_PATH.is_file():
        pytest.skip("SRD_CC_v5.1.pdf is gitignored and is not in this checkout")
    from scripts.extract_srd51_class_hit_dice import build_artifact

    fresh = build_artifact(PDF_PATH)
    artifact = _load()
    assert fresh["classes"] == artifact["classes"]
    assert fresh["short_rest"] == artifact["short_rest"]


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
    again, _monster = game.resolve_action(hero, "short rest", None)
    assert not again.state_changed
