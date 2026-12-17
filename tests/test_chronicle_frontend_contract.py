"""Chronicle optional leads must prefer quest_context derived fields over flag trees."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHRONICLE = REPO / "frontend" / "src" / "quests" / "adventureChronicle.ts"


def test_bandit_evidence_lead_uses_quest_context_outcome():
    text = CHRONICLE.read_text(encoding="utf-8")
    assert "nibBargainOutcomeForCharacter" in text
    assert "nib_ledger_bargain_gold" not in text.split("function banditEvidenceLead")[1].split("function shrineBellReturnLead")[0]


def test_chronicle_production_paths_avoid_flag_fallback_trees():
    text = CHRONICLE.read_text(encoding="utf-8")
    prod = text.split("export function nibBargainOutcome")[0]
    assert "nibBargainOutcomeFromFlags(character" not in prod
    assert "vault_hint_given" not in prod.split("function caldusLedgerPrepEligible")[1].split("export function nibBargainOutcome")[0]