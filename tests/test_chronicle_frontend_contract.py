"""Chronicle optional leads must prefer quest_context derived fields over flag trees."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHRONICLE = REPO / "frontend" / "src" / "quests" / "adventureChronicle.ts"


def test_bandit_evidence_lead_uses_quest_context_outcome():
    text = CHRONICLE.read_text(encoding="utf-8")
    assert "nibBargainOutcomeForCharacter" in text
    assert "nib_ledger_bargain_gold" not in text.split("function banditEvidenceLead")[1].split("function shrineBellReturnLead")[0]