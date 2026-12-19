"""Natural engine journey: no teleport, XP injection, forced rolls or HP edits.

This is engine/serialized-state evidence, not an API or browser playtest.
"""
import pytest

from tests.chapter_one_natural_helpers import run_natural_chapter_closure


@pytest.mark.parametrize(
    "character_class,seed",
    [("fighter", n) for n in (0, 1, 2, 3, 4, 8)]
    + [("rogue", n) for n in (0, 2, 6, 7, 9, 10)]
    + [("cleric", n) for n in (1, 7, 11)]
    + [("wizard", n) for n in (4, 5)],
)
def test_natural_chapter_closure(character_class, seed):
    run_natural_chapter_closure(character_class, seed)