"""Exactly-once internal energy ledger settlement for action receipts.

External AI provider calls are NOT exactly-once (provider may have answered before
we persisted). This module only guarantees the energy ledger never double-debits
or double-refunds for a given receipt key.
"""

from __future__ import annotations


def debit_ledger_ref(receipt_key: str) -> str:
    return f"debit:{receipt_key}"[:96]


def refund_ledger_ref(receipt_key: str) -> str:
    return f"refund:{receipt_key}"[:96]


BILLING_NONE = "none"
BILLING_HELD = "held"
BILLING_SETTLED = "settled"
BILLING_REFUNDED = "refunded"
