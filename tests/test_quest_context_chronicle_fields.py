"""quest_context derived fields — chronicle UI must not re-derive from raw flags."""

from __future__ import annotations

import pytest

from app.director.chapter_one_catalog import build_quest_context
from app.engine.chapter_one_prep import caldus_ledger_prep_eligible
from app.engine.nib_ledger_bargain import nib_ledger_bargain_outcome
from app.engine.service import GameEngine


def _hero(flags: dict[str, bool] | None = None):
    hero = GameEngine().create_character(1, "Chronicle", "human", "fighter")
    hero.quest_flags = dict(flags or {})
    return hero


def test_build_quest_context_exposes_ledger_bargain_outcome():
    hero = _hero(
        {
            "nib_ledger_bargain_resolved": True,
            "nib_ledger_bargain_discount": True,
            "nib_ledger_discount_available": True,
        }
    )
    ctx = build_quest_context(hero)
    assert ctx["nib_ledger_bargain_outcome"] == nib_ledger_bargain_outcome(hero.quest_flags)
    assert ctx["nib_ledger_bargain_outcome"] == "discount_available"


@pytest.mark.parametrize(
    "flags,expected",
    [
        ({}, False),
        (
            {
                "bandit_shrine_evidence": True,
                "bell_quest_complete": True,
                "vault_hint_given": True,
            },
            True,
        ),
    ],
)
def test_build_quest_context_caldus_ledger_prep(flags, expected):
    hero = _hero(flags)
    ctx = build_quest_context(hero)
    assert ctx["caldus_ledger_prep_eligible"] is caldus_ledger_prep_eligible(hero.quest_flags)
    assert ctx["caldus_ledger_prep_eligible"] is expected